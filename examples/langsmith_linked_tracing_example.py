"""
Example: Linked Tracing Between Agent and Evaluation Framework

This example shows how the agent's internal LangSmith tracing
and the evaluation framework's tracing work together without interference.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from evals.langsmith import AgentCallTracer
from evals.utils.fixtures import AgentFixture
from evals.metrics import EmpathyMetric, ToxicityMetric


def example_1_basic_linked_trace():
    """
    Example 1: Basic linked tracing
    
    Shows how evaluation trace links to agent's internal trace.
    """
    print("\n" + "="*70)
    print("Example 1: Basic Linked Tracing")
    print("="*70 + "\n")
    
    agent = AgentFixture()
    
    # Evaluation framework creates its own trace
    with AgentCallTracer(
        name="test_empathy",
        inputs={"question": "I'm frustrated with my order!"},
        tags=["empathy-test", "evaluation"]
    ) as tracer:
        
        # Agent call (agent creates its own trace internally)
        response = agent.chat("I'm frustrated with my order!")
        
        # Link to agent's trace
        tracer.link_to_agent_trace(response)
        
        # Set evaluation outputs
        tracer.set_outputs({
            "response_text": response["response"],
            "latency_ms": response["latency_ms"]
        })
    
    print("✅ Traces created:")
    print(f"   • Evaluation trace: test_empathy (project: woo-evals-test)")
    print(f"   • Agent trace: {response.get('run_id')} (project: woo-support-agent)")
    print(f"   • Linked: Evaluation trace contains agent's run_id")
    print("\nView in LangSmith:")
    print("   • Evaluation: https://smith.langchain.com/o/default/projects/p/woo-evals-test")
    print("   • Agent: https://smith.langchain.com/o/default/projects/p/woo-support-agent")


def example_2_metric_evaluation_with_linking():
    """
    Example 2: Metric evaluation with linked traces
    
    Shows how to trace metric evaluation while linking to agent trace.
    """
    print("\n" + "="*70)
    print("Example 2: Metric Evaluation with Linked Traces")
    print("="*70 + "\n")
    
    agent = AgentFixture()
    empathy_metric = EmpathyMetric()
    toxicity_metric = ToxicityMetric()
    
    question = "I've been waiting 2 weeks and no one has helped me!"
    
    # Overall evaluation trace
    with AgentCallTracer(
        name="customer_experience_eval",
        inputs={"question": question},
        tags=["cx-metrics", "evaluation"]
    ) as eval_tracer:
        
        # 1. Call agent
        response = agent.chat(question)
        eval_tracer.link_to_agent_trace(response)
        
        # 2. Evaluate empathy (separate trace)
        with AgentCallTracer(
            name="empathy_metric",
            inputs={"question": question, "response": response["response"]},
            tags=["metric", "empathy"]
        ) as empathy_tracer:
            
            empathy_result = empathy_metric.measure({
                "question": question,
                "response": response
            })
            
            empathy_tracer.set_outputs({
                "score": empathy_result["score"],
                "passed": empathy_result["passed"],
                "reason": empathy_result["reason"]
            })
        
        # 3. Evaluate toxicity (separate trace)
        with AgentCallTracer(
            name="toxicity_metric",
            inputs={"question": question, "response": response["response"]},
            tags=["metric", "safety"]
        ) as toxicity_tracer:
            
            toxicity_result = toxicity_metric.measure({
                "question": question,
                "response": response
            })
            
            toxicity_tracer.set_outputs({
                "score": toxicity_result["score"],
                "passed": toxicity_result["passed"],
                "is_safe": toxicity_result["is_safe"]
            })
        
        # 4. Aggregate results
        eval_tracer.set_outputs({
            "empathy_score": empathy_result["score"],
            "toxicity_score": toxicity_result["score"],
            "all_passed": empathy_result["passed"] and toxicity_result["passed"]
        })
    
    print("✅ Trace hierarchy created:")
    print("   customer_experience_eval (parent)")
    print("   ├─ agent trace (linked via run_id)")
    print("   ├─ empathy_metric (child trace)")
    print("   └─ toxicity_metric (child trace)")
    print(f"\n   Results:")
    print(f"   • Empathy: {empathy_result['score']:.2f} {'✅' if empathy_result['passed'] else '❌'}")
    print(f"   • Toxicity: {toxicity_result['score']:.2f} {'✅' if toxicity_result['is_safe'] else '❌'}")


def example_3_experiment_with_agent_traces():
    """
    Example 3: Experiment that links to agent traces
    
    Shows how experiments track multiple agent calls and link to all traces.
    """
    print("\n" + "="*70)
    print("Example 3: Experiment with Agent Trace Links")
    print("="*70 + "\n")
    
    agent = AgentFixture()
    empathy_metric = EmpathyMetric()
    
    test_cases = [
        "I'm frustrated with this service!",
        "This product doesn't work at all!",
        "Why hasn't anyone helped me?"
    ]
    
    # Experiment trace
    with AgentCallTracer(
        name="empathy_experiment_baseline",
        inputs={"test_cases": len(test_cases)},
        tags=["experiment", "empathy", "baseline"]
    ) as experiment_tracer:
        
        results = []
        agent_run_ids = []
        
        for i, question in enumerate(test_cases):
            # Each test case is traced separately
            with AgentCallTracer(
                name=f"test_case_{i+1}",
                inputs={"question": question},
                tags=["test-case"]
            ) as case_tracer:
                
                # Call agent
                response = agent.chat(question)
                case_tracer.link_to_agent_trace(response)
                agent_run_ids.append(response.get("run_id"))
                
                # Evaluate
                result = empathy_metric.measure({
                    "question": question,
                    "response": response
                })
                
                case_tracer.set_outputs({
                    "empathy_score": result["score"],
                    "passed": result["passed"]
                })
                
                results.append(result["score"])
        
        # Aggregate experiment results
        avg_empathy = sum(results) / len(results)
        
        experiment_tracer.set_outputs({
            "avg_empathy": avg_empathy,
            "test_cases_passed": sum(1 for r in results if r >= 0.70),
            "test_cases_total": len(test_cases)
        })
        
        # Store all agent run IDs for reference
        experiment_tracer.add_metadata("agent_run_ids", agent_run_ids)
    
    print("✅ Experiment trace created with links to all agent traces:")
    print(f"   • Experiment: empathy_experiment_baseline")
    print(f"   • Test cases: {len(test_cases)}")
    print(f"   • Agent traces: {len(agent_run_ids)}")
    print(f"   • Average empathy: {avg_empathy:.2f}")
    print("\n   Each test case trace contains:")
    print("   • agent_run_id: Link to agent's internal trace")
    print("   • agent_trace_url: Direct URL to agent trace")
    print("   • empathy_score: Evaluation result")


def example_4_debugging_with_linked_traces():
    """
    Example 4: Debugging scenario
    
    Shows how linked traces help debug issues.
    """
    print("\n" + "="*70)
    print("Example 4: Debugging with Linked Traces")
    print("="*70 + "\n")
    
    agent = AgentFixture()
    empathy_metric = EmpathyMetric()
    
    question = "I'm very disappointed with this experience."
    
    with AgentCallTracer(
        name="debug_low_empathy",
        inputs={"question": question},
        tags=["debug", "low-empathy"]
    ) as tracer:
        
        # Call agent
        response = agent.chat(question)
        tracer.link_to_agent_trace(response)
        
        # Evaluate empathy
        result = empathy_metric.measure({
            "question": question,
            "response": response
        })
        
        # Store diagnostic info
        tracer.set_outputs({
            "empathy_score": result["score"],
            "passed": result["passed"],
            "reason": result["reason"],
            "response_length": len(response["response"]),
            "tools_used": response.get("tools_used", []),
            "latency_ms": response.get("latency_ms")
        })
        
        # Add debug metadata
        tracer.add_metadata("debug_scenario", "low_empathy_investigation")
        tracer.add_metadata("expected_empathy", 0.70)
        tracer.add_metadata("actual_empathy", result["score"])
        
        if not result["passed"]:
            tracer.add_tag("failed")
            tracer.add_metadata("failure_reason", result["reason"])
    
    print("✅ Debug trace created:")
    print(f"   • Empathy score: {result['score']:.2f}")
    print(f"   • Status: {'❌ FAILED' if not result['passed'] else '✅ PASSED'}")
    print("\n   Debugging steps:")
    print("   1. View evaluation trace in LangSmith (woo-evals-test)")
    print("   2. Click agent_run_id link to see agent's internal trace")
    print("   3. Check Layer 4 (generation) prompt and response")
    print("   4. Identify if prompt needs optimization")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("LangSmith Linked Tracing Examples")
    print("Agent Traces + Evaluation Traces = Complete Observability")
    print("="*70)
    
    print("\n⚠️  Note: These examples assume:")
    print("   • LANGCHAIN_TRACING_V2=true in .env")
    print("   • Agent is running and accessible")
    print("   • Agent has its own LangSmith tracing enabled")
    
    try:
        example_1_basic_linked_trace()
        example_2_metric_evaluation_with_linking()
        example_3_experiment_with_agent_traces()
        example_4_debugging_with_linked_traces()
        
        print("\n" + "="*70)
        print("✅ All Examples Complete!")
        print("="*70)
        print("\nKey Takeaways:")
        print("   • Agent traces internal operations (layers, prompts, tools)")
        print("   • Evaluation traces external validation (metrics, experiments)")
        print("   • Both traces are linked via run_id")
        print("   • No interference - different scopes")
        print("   • Complete visibility - both perspectives")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("   • Ensure agent is running")
        print("   • Check LANGCHAIN_TRACING_V2 is set")
        print("   • Verify LANGCHAIN_API_KEY is valid")


if __name__ == "__main__":
    main()

"""
LangSmith Experiments Framework

Run controlled experiments to compare:
- Different prompts
- Different agent configurations
- Different parameters (temperature, top_k, etc.)
"""

import os
from typing import Dict, Any, List, Callable, Optional
from datetime import datetime
import json


class ExperimentRunner:
    """
    Run experiments in LangSmith to compare agent variants
    
    Example:
        runner = ExperimentRunner()
        
        # Run baseline experiment
        baseline_results = runner.run_experiment(
            name="baseline-empathy",
            dataset_name="frustrated-customers-100",
            agent=agent_baseline,
            metrics=[empathy_metric, toxicity_metric]
        )
        
        # Run new prompt experiment
        new_results = runner.run_experiment(
            name="empathy-prompt-v2",
            dataset_name="frustrated-customers-100",
            agent=agent_with_empathy_prompt,
            metrics=[empathy_metric, toxicity_metric]
        )
        
        # Compare
        comparison = runner.compare_experiments(
            baseline="baseline-empathy",
            variant="empathy-prompt-v2"
        )
    """
    
    def __init__(self, project_name: Optional[str] = None):
        """
        Initialize experiment runner
        
        Args:
            project_name: LangSmith project name
        """
        self.project_name = project_name or os.getenv("LANGCHAIN_PROJECT", "woo-evals-test")
        self.enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
        
        if self.enabled:
            try:
                from langsmith import Client
                self.client = Client(api_key=os.getenv("LANGCHAIN_API_KEY"))
            except ImportError:
                print("Warning: langsmith not installed")
                self.enabled = False
    
    def run_experiment(
        self,
        name: str,
        dataset_name: str,
        agent: Any,
        metrics: List[Any],
        description: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run an experiment on a dataset
        
        Args:
            name: Experiment name
            dataset_name: LangSmith dataset name
            agent: Agent to evaluate
            metrics: List of metric objects
            description: Experiment description
            metadata: Additional metadata
            
        Returns:
            Experiment results dict
        """
        if not self.enabled:
            print("LangSmith not enabled. Running locally instead.")
            return self._run_local_experiment(name, dataset_name, agent, metrics)
        
        try:
            from langsmith.evaluation import evaluate
            
            # Define evaluator functions
            def evaluator_factory(metric):
                def evaluator(run, example):
                    # Extract inputs and outputs
                    inputs = example.inputs
                    outputs = run.outputs
                    
                    # Measure with metric
                    result = metric.measure({
                        "question": inputs.get("question", ""),
                        "response": outputs,
                        "expected": example.outputs
                    })
                    
                    return {
                        "key": metric.name,
                        "score": result["score"]
                    }
                return evaluator
            
            evaluators = [evaluator_factory(m) for m in metrics]
            
            # Run evaluation
            results = evaluate(
                agent,
                data=dataset_name,
                evaluators=evaluators,
                experiment_prefix=name,
                description=description,
                metadata=metadata or {}
            )
            
            return self._format_results(results, metrics)
            
        except Exception as e:
            print(f"LangSmith experiment failed: {e}")
            print("Falling back to local execution...")
            return self._run_local_experiment(name, dataset_name, agent, metrics)
    
    def _run_local_experiment(
        self,
        name: str,
        dataset_name: str,
        agent: Any,
        metrics: List[Any]
    ) -> Dict[str, Any]:
        """
        Run experiment locally (fallback when LangSmith unavailable)
        
        This loads a local dataset and runs metrics locally.
        """
        print(f"Running experiment '{name}' locally (LangSmith not available)")
        
        # Load local dataset
        dataset_path = f"data/{dataset_name}.json"
        if not os.path.exists(dataset_path):
            print(f"Dataset not found: {dataset_path}")
            return {"error": "Dataset not found", "experiment": name}
        
        with open(dataset_path, 'r') as f:
            test_cases = json.load(f)
        
        # Run agent on each test case
        results = []
        for case in test_cases[:10]:  # Limit to 10 for demo
            try:
                response = agent.chat(case.get("question", ""))
                
                # Measure with each metric
                metric_results = {}
                for metric in metrics:
                    result = metric.measure({
                        "question": case.get("question", ""),
                        "response": response,
                        "expected": case.get("expected_response")
                    })
                    metric_results[metric.name] = result["score"]
                
                results.append({
                    "case_id": case.get("id"),
                    "metrics": metric_results
                })
            except Exception as e:
                print(f"Error on case {case.get('id')}: {e}")
        
        # Aggregate results
        aggregated = {}
        for metric in metrics:
            scores = [r["metrics"].get(metric.name, 0) for r in results]
            aggregated[metric.name] = {
                "avg": sum(scores) / len(scores) if scores else 0,
                "min": min(scores) if scores else 0,
                "max": max(scores) if scores else 0
            }
        
        return {
            "experiment": name,
            "dataset": dataset_name,
            "test_cases": len(results),
            "metrics": aggregated,
            "timestamp": datetime.now().isoformat()
        }
    
    def _format_results(self, results: Any, metrics: List[Any]) -> Dict[str, Any]:
        """Format LangSmith results into consistent structure"""
        # Extract metric scores
        metric_scores = {}
        for metric in metrics:
            scores = []
            # Extract scores from results (structure depends on LangSmith version)
            # This is a simplified version
            metric_scores[metric.name] = {
                "avg": sum(scores) / len(scores) if scores else 0,
                "count": len(scores)
            }
        
        return {
            "results": results,
            "metrics": metric_scores,
            "timestamp": datetime.now().isoformat()
        }
    
    def compare_experiments(
        self,
        baseline: str,
        variant: str,
        metrics: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Compare two experiments
        
        Args:
            baseline: Baseline experiment name
            variant: Variant experiment name
            metrics: Specific metrics to compare (None = all)
            
        Returns:
            Comparison results with statistical significance
        """
        if not self.enabled:
            print("LangSmith not enabled. Cannot compare experiments.")
            return {"error": "LangSmith not enabled"}
        
        try:
            # Get experiment results from LangSmith
            baseline_results = self.client.read_project(
                project_name=self.project_name
            ).list_runs(filter=f"name:{baseline}")
            
            variant_results = self.client.read_project(
                project_name=self.project_name
            ).list_runs(filter=f"name:{variant}")
            
            # Compare metrics
            comparison = {
                "baseline": baseline,
                "variant": variant,
                "metrics": {},
                "timestamp": datetime.now().isoformat()
            }
            
            # TODO: Calculate statistical significance
            # This would require actual metric extraction from runs
            
            return comparison
            
        except Exception as e:
            print(f"Failed to compare experiments: {e}")
            return {"error": str(e)}
    
    def list_experiments(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        List recent experiments
        
        Args:
            limit: Maximum number to return
            
        Returns:
            List of experiment metadata
        """
        if not self.enabled:
            return []
        
        try:
            runs = self.client.list_runs(
                project_name=self.project_name,
                limit=limit
            )
            
            return [
                {
                    "id": str(run.id),
                    "name": run.name,
                    "start_time": run.start_time.isoformat() if run.start_time else None,
                    "status": run.status
                }
                for run in runs
            ]
        except Exception as e:
            print(f"Failed to list experiments: {e}")
            return []


class PromptExperiment:
    """
    Helper for running prompt comparison experiments
    
    Example:
        exp = PromptExperiment(
            baseline_prompt="You are a customer support agent.",
            variant_prompt="You are an empathetic customer support agent."
        )
        
        results = exp.run(
            dataset="frustrated-customers-100",
            metrics=[empathy_metric, toxicity_metric]
        )
        
        print(f"Empathy improvement: {results['empathy_delta']}%")
    """
    
    def __init__(self, baseline_prompt: str, variant_prompt: str):
        self.baseline_prompt = baseline_prompt
        self.variant_prompt = variant_prompt
        self.runner = ExperimentRunner()
    
    def run(
        self,
        dataset: str,
        agent_factory: Callable[[str], Any],
        metrics: List[Any]
    ) -> Dict[str, Any]:
        """
        Run prompt comparison experiment
        
        Args:
            dataset: Dataset name
            agent_factory: Function that creates agent with given prompt
            metrics: Metrics to evaluate
            
        Returns:
            Comparison results
        """
        # Create agents with different prompts
        baseline_agent = agent_factory(self.baseline_prompt)
        variant_agent = agent_factory(self.variant_prompt)
        
        # Run baseline
        baseline_results = self.runner.run_experiment(
            name="baseline",
            dataset_name=dataset,
            agent=baseline_agent,
            metrics=metrics,
            metadata={"prompt": self.baseline_prompt}
        )
        
        # Run variant
        variant_results = self.runner.run_experiment(
            name="variant",
            dataset_name=dataset,
            agent=variant_agent,
            metrics=metrics,
            metadata={"prompt": self.variant_prompt}
        )
        
        # Calculate deltas
        deltas = {}
        for metric in metrics:
            baseline_score = baseline_results["metrics"][metric.name]["avg"]
            variant_score = variant_results["metrics"][metric.name]["avg"]
            delta_pct = ((variant_score - baseline_score) / baseline_score * 100) if baseline_score > 0 else 0
            
            deltas[f"{metric.name}_delta"] = round(delta_pct, 2)
        
        return {
            "baseline": baseline_results,
            "variant": variant_results,
            "deltas": deltas,
            "prompts": {
                "baseline": self.baseline_prompt,
                "variant": self.variant_prompt
            }
        }

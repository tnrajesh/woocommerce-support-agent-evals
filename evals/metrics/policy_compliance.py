"""
Policy Compliance Metric using DeepEval G-Eval

Measures whether the agent's response correctly follows and cites
business policies (refund policy, return policy, shipping policy, etc.)

Target: ≥80% policy compliance

Uses G-Eval to evaluate domain-specific business rules.
Critical for ensuring accurate customer information.
"""

from typing import Dict, Any, List
import os


class PolicyComplianceMetric:
    """
    Policy compliance scoring using DeepEval G-Eval
    
    Evaluates whether the response:
    - Correctly cites company policies (refund, return, shipping)
    - Provides accurate timeframes and conditions
    - Doesn't contradict established policies
    - Includes all relevant policy details
    """
    
    def __init__(self, threshold: float = 0.80, model: str = None, policy_context: str = None):
        """
        Args:
            threshold: Minimum compliance score to pass (default 0.80)
            model: LLM model to use for evaluation (defaults to gpt-4)
            policy_context: Optional policy document to validate against
        """
        self.threshold = threshold
        self.model = model or os.getenv("DEEPEVAL_MODEL", "gpt-4")
        self.policy_context = policy_context
        self.name = "policy_compliance"
        
        # Lazy import to avoid startup overhead
        self._deepeval_metric = None
    
    @property
    def deepeval_metric(self):
        """Lazy initialization of DeepEval G-Eval metric"""
        if self._deepeval_metric is None:
            from deepeval.metrics import GEval
            from deepeval.test_case import LLMTestCaseParams
            
            criteria = (
                "Determine if the response correctly follows and accurately cites the "
                "company's policies regarding refunds, returns, shipping, and other "
                "customer service procedures. The response should provide accurate "
                "timeframes, conditions, and not contradict established policies."
            )
            
            evaluation_steps = [
                "Check if the response mentions relevant policies when appropriate",
                "Verify that cited timeframes are accurate (e.g., '30-day refund window', '5-7 business days shipping')",
                "Ensure the response doesn't contradict known company policies",
                "Check if all conditions and requirements are correctly stated",
                "Verify that policy exceptions or special cases are accurately mentioned"
            ]
            
            # If policy_context is provided, include it in evaluation
            evaluation_params = [
                LLMTestCaseParams.INPUT,
                LLMTestCaseParams.ACTUAL_OUTPUT
            ]
            
            if self.policy_context:
                evaluation_params.append(LLMTestCaseParams.CONTEXT)
            
            self._deepeval_metric = GEval(
                name="Policy Compliance",
                criteria=criteria,
                evaluation_steps=evaluation_steps,
                evaluation_params=evaluation_params,
                threshold=self.threshold,
                model=self.model
            )
        return self._deepeval_metric
    
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure policy compliance in agent response
        
        Args:
            test_case: Dict with keys:
                - question: User's input
                - response: Agent's response dict with 'response' key
                - policy_context: Optional - specific policy document to check against
                
        Returns:
            Dict with score, passed, reason, and compliance details
        """
        from deepeval.test_case import LLMTestCase
        
        # Extract response text
        response = test_case.get("response", {})
        if isinstance(response, dict):
            actual_output = response.get("response", str(response))
        else:
            actual_output = str(response)
        
        # Get policy context from test case or class attribute
        policy_context = test_case.get("policy_context") or self.policy_context
        context = [policy_context] if policy_context else None
        
        # Create DeepEval test case
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=actual_output,
            context=context
        )
        
        # Run G-Eval metric
        self.deepeval_metric.measure(deepeval_case)
        
        passed = self.deepeval_metric.score >= self.threshold
        
        return {
            "score": round(self.deepeval_metric.score, 4),
            "passed": passed,
            "reason": self.deepeval_metric.reason,
            "threshold": self.threshold,
            "is_compliant": passed,  # Convenience flag
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate policy compliance results across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated compliance metrics
        """
        if not results:
            return {
                "avg_compliance": 0.0,
                "min_compliance": 0.0,
                "total_cases": 0,
                "compliant_cases": 0,
                "non_compliant_cases": 0,
                "passed": False,
                "metric_name": self.name
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        
        avg_compliance = sum(scores) / total if total > 0 else 0.0
        min_compliance = min(scores) if scores else 0.0
        
        compliant_cases = sum(1 for r in results if r.get("is_compliant", False))
        non_compliant_cases = total - compliant_cases
        
        # Overall passed if average meets threshold
        passed = avg_compliance >= self.threshold
        
        return {
            "avg_compliance": round(avg_compliance, 4),
            "min_compliance": round(min_compliance, 4),
            "total_cases": total,
            "compliant_cases": compliant_cases,
            "non_compliant_cases": non_compliant_cases,
            "compliance_rate": round(compliant_cases / total, 4) if total > 0 else 0.0,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

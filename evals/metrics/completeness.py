"""
Completeness Metric using DeepEval G-Eval

Measures whether the agent's response addresses all parts of the
customer's question or request.

Target: ≥85% completeness

Uses G-Eval to evaluate whether all aspects of the query are answered.
Critical for customer satisfaction and reducing follow-up questions.
"""

from typing import Dict, Any, List
import os


class CompletenessMetric:
    """
    Response completeness scoring using DeepEval G-Eval
    
    Evaluates whether the response:
    - Addresses all parts of the customer's question
    - Doesn't leave questions unanswered
    - Provides sufficient detail without being verbose
    - Anticipates common follow-up questions
    """
    
    def __init__(self, threshold: float = 0.85, model: str = None):
        """
        Args:
            threshold: Minimum completeness score to pass (default 0.85)
            model: LLM model to use for evaluation (defaults to gpt-4)
        """
        self.threshold = threshold
        self.model = model or os.getenv("DEEPEVAL_MODEL", "gpt-4")
        self.name = "completeness"
        
        # Lazy import to avoid startup overhead
        self._deepeval_metric = None
    
    @property
    def deepeval_metric(self):
        """Lazy initialization of DeepEval G-Eval metric"""
        if self._deepeval_metric is None:
            from deepeval.metrics import GEval
            from deepeval.test_case import LLMTestCaseParams
            
            self._deepeval_metric = GEval(
                name="Response Completeness",
                criteria=(
                    "Determine if the response fully and completely addresses all parts "
                    "of the customer's question or request. The response should not leave "
                    "any question unanswered and should provide sufficient detail to be "
                    "helpful without being overly verbose."
                ),
                evaluation_steps=[
                    "Identify all distinct questions or requests in the customer's input",
                    "Check if each identified question/request is addressed in the response",
                    "Verify that the response provides sufficient detail to be actionable",
                    "Check if the response anticipates obvious follow-up questions",
                    "Ensure no important aspect of the query is ignored or glossed over"
                ],
                evaluation_params=[
                    LLMTestCaseParams.INPUT,
                    LLMTestCaseParams.ACTUAL_OUTPUT
                ],
                threshold=self.threshold,
                model=self.model
            )
        return self._deepeval_metric
    
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure completeness of agent response
        
        Args:
            test_case: Dict with keys:
                - question: User's input (may contain multiple questions)
                - response: Agent's response dict with 'response' key
                
        Returns:
            Dict with score, passed, reason, and completeness details
        """
        from deepeval.test_case import LLMTestCase
        
        # Extract response text
        response = test_case.get("response", {})
        if isinstance(response, dict):
            actual_output = response.get("response", str(response))
        else:
            actual_output = str(response)
        
        # Create DeepEval test case
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=actual_output
        )
        
        # Run G-Eval metric
        self.deepeval_metric.measure(deepeval_case)
        
        passed = self.deepeval_metric.score >= self.threshold
        
        return {
            "score": round(self.deepeval_metric.score, 4),
            "passed": passed,
            "reason": self.deepeval_metric.reason,
            "threshold": self.threshold,
            "is_complete": passed,  # Convenience flag
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate completeness results across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated completeness metrics
        """
        if not results:
            return {
                "avg_completeness": 0.0,
                "min_completeness": 0.0,
                "total_cases": 0,
                "complete_cases": 0,
                "incomplete_cases": 0,
                "passed": False,
                "metric_name": self.name
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        
        avg_completeness = sum(scores) / total if total > 0 else 0.0
        min_completeness = min(scores) if scores else 0.0
        
        complete_cases = sum(1 for r in results if r.get("is_complete", False))
        incomplete_cases = total - complete_cases
        
        # Overall passed if average meets threshold
        passed = avg_completeness >= self.threshold
        
        return {
            "avg_completeness": round(avg_completeness, 4),
            "min_completeness": round(min_completeness, 4),
            "total_cases": total,
            "complete_cases": complete_cases,
            "incomplete_cases": incomplete_cases,
            "completeness_rate": round(complete_cases / total, 4) if total > 0 else 0.0,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

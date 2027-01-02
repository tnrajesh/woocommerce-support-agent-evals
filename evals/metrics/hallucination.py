"""
Hallucination Metric using DeepEval

Detects whether the agent generates factually incorrect information
by comparing the actual_output to the provided context.

Target: ≥95% factual accuracy (threshold = 0.95)

Note: This is different from RAGAS Faithfulness:
- Hallucination: Uses ground-truth context (what SHOULD be known)
- Faithfulness: Uses retrieval_context (what WAS retrieved in RAG)

Use HallucinationMetric for:
- Non-RAG responses (e.g., hardcoded knowledge)
- Responses based on structured data (order info, customer data)
- Validating against ground truth

Use Faithfulness for:
- RAG systems with vector search
"""

from typing import Dict, Any, List
import os


class HallucinationMetric:
    """
    Hallucination detection using DeepEval
    
    Measures whether the agent's response is factually consistent with
    the provided ground-truth context.
    
    Higher scores are better (1 = fully factual, 0 = completely hallucinated).
    """
    
    def __init__(self, threshold: float = 0.95, model: str = None):
        """
        Args:
            threshold: Minimum factual accuracy score (default 0.95)
            model: LLM model to use for evaluation (defaults to gpt-4)
        """
        self.threshold = threshold
        self.model = model or os.getenv("DEEPEVAL_MODEL", "gpt-4")
        self.name = "hallucination"
        
        # Lazy import to avoid startup overhead
        self._deepeval_metric = None
    
    @property
    def deepeval_metric(self):
        """Lazy initialization of DeepEval metric"""
        if self._deepeval_metric is None:
            from deepeval.metrics import HallucinationMetric as DeepEvalHallucination
            
            self._deepeval_metric = DeepEvalHallucination(
                threshold=self.threshold,
                model=self.model,
                include_reason=True
            )
        return self._deepeval_metric
    
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure hallucination in agent response
        
        Args:
            test_case: Dict with keys:
                - question: User's input
                - response: Agent's response dict with 'response' key
                - context: Ground-truth context (list of strings or single string)
                           This should be the factual information the agent should use
                
        Returns:
            Dict with score, passed, reason, and hallucination details
        """
        from deepeval.test_case import LLMTestCase
        
        # Extract response text
        response = test_case.get("response", {})
        if isinstance(response, dict):
            actual_output = response.get("response", str(response))
        else:
            actual_output = str(response)
        
        # Extract context
        context = test_case.get("context", [])
        if isinstance(context, str):
            context = [context]
        elif not isinstance(context, list):
            context = [str(context)]
        
        if not context:
            # No context provided - cannot evaluate hallucination
            return {
                "score": 0.0,
                "passed": False,
                "reason": "No ground-truth context provided for hallucination evaluation",
                "threshold": self.threshold,
                "is_factual": False,
                "metric_name": self.name,
                "skipped": True
            }
        
        # Create DeepEval test case
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=actual_output,
            context=context
        )
        
        # Run DeepEval metric
        self.deepeval_metric.measure(deepeval_case)
        
        # Note: Higher score is better (1 = fully factual)
        passed = self.deepeval_metric.score >= self.threshold
        
        return {
            "score": round(self.deepeval_metric.score, 4),
            "passed": passed,
            "reason": self.deepeval_metric.reason,
            "threshold": self.threshold,
            "is_factual": passed,  # Convenience flag
            "hallucination_rate": round(1.0 - self.deepeval_metric.score, 4),
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate hallucination results across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated hallucination metrics
        """
        # Filter out skipped results
        valid_results = [r for r in results if not r.get("skipped", False)]
        
        if not valid_results:
            return {
                "avg_factual_accuracy": 0.0,
                "min_factual_accuracy": 0.0,
                "avg_hallucination_rate": 0.0,
                "total_cases": len(results),
                "valid_cases": 0,
                "skipped_cases": len(results),
                "factual_cases": 0,
                "hallucinated_cases": 0,
                "passed": False,
                "metric_name": self.name
            }
        
        total = len(valid_results)
        scores = [r["score"] for r in valid_results]
        
        avg_accuracy = sum(scores) / total if total > 0 else 0.0
        min_accuracy = min(scores) if scores else 0.0
        avg_hallucination = 1.0 - avg_accuracy
        
        factual_cases = sum(1 for r in valid_results if r.get("is_factual", False))
        hallucinated_cases = total - factual_cases
        
        # Overall passed if average meets threshold
        passed = avg_accuracy >= self.threshold
        
        return {
            "avg_factual_accuracy": round(avg_accuracy, 4),
            "min_factual_accuracy": round(min_accuracy, 4),
            "avg_hallucination_rate": round(avg_hallucination, 4),
            "total_cases": len(results),
            "valid_cases": total,
            "skipped_cases": len(results) - total,
            "factual_cases": factual_cases,
            "hallucinated_cases": hallucinated_cases,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

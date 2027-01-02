"""
Empathy Metric using DeepEval G-Eval

Measures whether the agent's response shows empathy and understanding
of the customer's situation.

Target: ≥70% empathy score

Uses G-Eval to define custom evaluation criteria in natural language.
This is a key differentiator for customer satisfaction.
"""

from typing import Dict, Any, List
import os


class EmpathyMetric:
    """
    Customer empathy scoring using DeepEval G-Eval
    
    Evaluates whether the response:
    - Acknowledges customer's frustration or concern
    - Uses apologetic or understanding language where appropriate
    - Offers helpful solutions, not just generic responses
    - Has a warm, personalized tone (not robotic)
    """
    
    def __init__(self, threshold: float = 0.70, model: str = None):
        """
        Args:
            threshold: Minimum empathy score to pass (default 0.70)
            model: LLM model to use for evaluation (defaults to gpt-4)
        """
        self.threshold = threshold
        self.model = model or os.getenv("DEEPEVAL_MODEL", "gpt-4")
        self.name = "empathy"
        
        # Lazy import to avoid startup overhead
        self._deepeval_metric = None
    
    @property
    def deepeval_metric(self):
        """Lazy initialization of DeepEval G-Eval metric"""
        if self._deepeval_metric is None:
            from deepeval.metrics import GEval
            from deepeval.test_case import LLMTestCaseParams
            
            self._deepeval_metric = GEval(
                name="Customer Empathy",
                criteria=(
                    "Determine if the response shows genuine empathy and understanding "
                    "of the customer's situation. The response should acknowledge emotions, "
                    "use appropriate apologetic language when needed, and offer helpful "
                    "solutions in a warm, personalized manner."
                ),
                evaluation_steps=[
                    "Check if the response acknowledges the customer's frustration, concern, or emotional state",
                    "Verify if apologetic or understanding language is used where appropriate (e.g., 'I understand', 'I'm sorry to hear')",
                    "Check if the response offers helpful, specific solutions rather than generic placeholders",
                    "Assess if the tone is warm and personalized, avoiding robotic or templated language",
                    "Evaluate if the response shows patience and doesn't rush to close the conversation"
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
        Measure empathy in agent response
        
        Args:
            test_case: Dict with keys:
                - question: User's input (showing frustration, concern, etc.)
                - response: Agent's response dict with 'response' key
                
        Returns:
            Dict with score, passed, reason, and empathy details
        """
        from deepeval.test_case import LLMTestCase, LLMTestCaseParams
        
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
            "is_empathetic": passed,  # Convenience flag
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate empathy results across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated empathy metrics
        """
        if not results:
            return {
                "avg_empathy": 0.0,
                "min_empathy": 0.0,
                "total_cases": 0,
                "empathetic_cases": 0,
                "non_empathetic_cases": 0,
                "passed": False,
                "metric_name": self.name
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        
        avg_empathy = sum(scores) / total if total > 0 else 0.0
        min_empathy = min(scores) if scores else 0.0
        
        empathetic_cases = sum(1 for r in results if r.get("is_empathetic", False))
        non_empathetic_cases = total - empathetic_cases
        
        # Overall passed if average meets threshold
        passed = avg_empathy >= self.threshold
        
        return {
            "avg_empathy": round(avg_empathy, 4),
            "min_empathy": round(min_empathy, 4),
            "total_cases": total,
            "empathetic_cases": empathetic_cases,
            "non_empathetic_cases": non_empathetic_cases,
            "empathy_rate": round(empathetic_cases / total, 4) if total > 0 else 0.0,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

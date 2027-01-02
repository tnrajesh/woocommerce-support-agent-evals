"""
Faithfulness Metric using RAGAS

Measures whether the agent's response is grounded in the tool outputs.
Target: ≥95%

Uses RAGAS faithfulness metric to detect hallucinations.
"""

from typing import Dict, Any, List
from ragas.metrics import faithfulness
from ragas import evaluate
from datasets import Dataset


class FaithfulnessMetric:
    """
    Calculates faithfulness score using RAGAS
    
    Ensures the agent only states information that came from tool outputs,
    preventing hallucination.
    """
    
    def __init__(self, threshold: float = 0.95):
        self.threshold = threshold
        self.name = "faithfulness"
        self.ragas_metric = faithfulness
        
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure faithfulness for a single test case
        
        Args:
            test_case: Dict with keys:
                - response: Agent's final response text
                - contexts: List of tool output contexts
                - question: Original user query
                
        Returns:
            Dict with faithfulness score
        """
        response_text = test_case.get("response", {}).get("response", "")
        contexts = test_case.get("contexts", [])
        question = test_case.get("question", "")
        
        if not contexts:
            # No tool outputs means response should be minimal/generic
            # High faithfulness if response is short and doesn't make specific claims
            if len(response_text.split()) < 20:
                score = 1.0
                reason = "No contexts provided, response appropriately generic"
            else:
                score = 0.5
                reason = "No contexts but gave detailed response - potential hallucination"
        else:
            try:
                # Prepare data for RAGAS
                data = {
                    "question": [question],
                    "answer": [response_text],
                    "contexts": [contexts]
                }
                dataset = Dataset.from_dict(data)
                
                # Run RAGAS evaluation
                result = evaluate(dataset, metrics=[self.ragas_metric])
                score = result["faithfulness"]
                reason = "RAGAS faithfulness score calculated"
                
            except Exception as e:
                # Fallback: simple keyword matching
                score = self._simple_faithfulness_check(response_text, contexts)
                reason = f"RAGAS failed ({str(e)}), used fallback method"
        
        passed = score >= self.threshold
        
        return {
            "score": round(score, 4),
            "passed": passed,
            "reason": reason,
            "metric_name": self.name
        }
    
    def _simple_faithfulness_check(self, response: str, contexts: List[str]) -> float:
        """
        Fallback faithfulness check using keyword overlap
        
        Not as sophisticated as RAGAS but better than nothing
        """
        if not contexts:
            return 0.5
        
        # Combine all contexts
        combined_context = " ".join(contexts).lower()
        response_lower = response.lower()
        
        # Extract claims from response (very basic)
        response_words = set(response_lower.split())
        context_words = set(combined_context.split())
        
        # Calculate overlap
        if not response_words:
            return 1.0
        
        overlap = len(response_words & context_words)
        overlap_ratio = overlap / len(response_words)
        
        # High overlap suggests grounding
        return min(overlap_ratio * 1.2, 1.0)  # Boost slightly
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate faithfulness across multiple test cases
        """
        if not results:
            return {
                "faithfulness": 0.0,
                "total_cases": 0,
                "highly_faithful": 0,
                "passed": False
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        avg_faithfulness = sum(scores) / total
        
        highly_faithful = sum(1 for s in scores if s >= 0.95)
        passed = avg_faithfulness >= self.threshold
        
        return {
            "faithfulness": round(avg_faithfulness, 4),
            "total_cases": total,
            "highly_faithful": highly_faithful,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

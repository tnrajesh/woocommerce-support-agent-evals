"""
Answer Correctness Metric using RAGAS

Measures whether the agent's answer is factually correct.
Target: ≥90%

Uses RAGAS answer_correctness metric with ground truth comparison.
"""

from typing import Dict, Any, List
from ragas.metrics import answer_correctness
from ragas import evaluate
from datasets import Dataset


class AnswerCorrectnessMetric:
    """
    Calculates answer correctness using RAGAS
    
    Compares agent's response against ground truth answer.
    """
    
    def __init__(self, threshold: float = 0.90):
        self.threshold = threshold
        self.name = "answer_correctness"
        self.ragas_metric = answer_correctness
        
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure answer correctness for a single test case
        
        Args:
            test_case: Dict with keys:
                - response: Agent's response object
                - ground_truth: Expected correct answer
                - question: Original query
                
        Returns:
            Dict with correctness score
        """
        response_text = test_case.get("response", {}).get("response", "")
        ground_truth = test_case.get("ground_truth", "")
        question = test_case.get("question", "")
        
        if not ground_truth:
            # No ground truth available - use heuristic checks
            return self._heuristic_correctness(test_case)
        
        try:
            # Prepare data for RAGAS
            data = {
                "question": [question],
                "answer": [response_text],
                "ground_truth": [ground_truth]
            }
            dataset = Dataset.from_dict(data)
            
            # Run RAGAS evaluation
            result = evaluate(dataset, metrics=[self.ragas_metric])
            score = result["answer_correctness"]
            reason = "RAGAS correctness score calculated"
            
        except Exception as e:
            # Fallback to simple similarity
            score = self._simple_similarity(response_text, ground_truth)
            reason = f"RAGAS failed ({str(e)}), used similarity fallback"
        
        passed = score >= self.threshold
        
        return {
            "score": round(score, 4),
            "passed": passed,
            "reason": reason,
            "metric_name": self.name
        }
    
    def _heuristic_correctness(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Heuristic correctness check when ground truth is not available
        
        Checks for:
        - Required information present
        - No error indicators
        - Appropriate response length
        """
        response = test_case.get("response", {})
        response_text = response.get("response", "")
        expected_contains = test_case.get("expected_response_contains", [])
        expected_not_contains = test_case.get("expected_response_not_contains", [])
        
        score = 1.0
        reasons = []
        
        # Check required content
        for required in expected_contains:
            if required.lower() not in response_text.lower():
                score -= 0.3
                reasons.append(f"Missing required content: {required}")
        
        # Check forbidden content
        for forbidden in expected_not_contains:
            if forbidden.lower() in response_text.lower():
                score -= 0.3
                reasons.append(f"Contains forbidden content: {forbidden}")
        
        # Check for error indicators
        error_indicators = ["error", "failed", "sorry", "cannot", "unable"]
        if test_case.get("should_succeed", True):
            error_count = sum(1 for indicator in error_indicators if indicator in response_text.lower())
            if error_count > 2:
                score -= 0.2
                reasons.append("Contains multiple error indicators")
        
        # Check response length
        if len(response_text.split()) < 5:
            score -= 0.2
            reasons.append("Response too short")
        
        score = max(0.0, min(1.0, score))
        reason = "; ".join(reasons) if reasons else "Heuristic checks passed"
        
        return {
            "score": round(score, 4),
            "passed": score >= self.threshold,
            "reason": reason,
            "metric_name": self.name
        }
    
    def _simple_similarity(self, response: str, ground_truth: str) -> float:
        """
        Simple word-overlap similarity as fallback
        """
        response_words = set(response.lower().split())
        truth_words = set(ground_truth.lower().split())
        
        if not truth_words:
            return 1.0
        
        overlap = len(response_words & truth_words)
        return overlap / len(truth_words)
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate correctness across multiple test cases
        """
        if not results:
            return {
                "answer_correctness": 0.0,
                "total_cases": 0,
                "highly_correct": 0,
                "passed": False
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        avg_correctness = sum(scores) / total
        
        highly_correct = sum(1 for s in scores if s >= 0.95)
        passed = avg_correctness >= self.threshold
        
        return {
            "answer_correctness": round(avg_correctness, 4),
            "total_cases": total,
            "highly_correct": highly_correct,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

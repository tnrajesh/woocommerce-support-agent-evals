"""
Containment Rate Metric

Measures whether the agent resolved the issue without human escalation.
Target: ≥85%

Containment = (non_escalated_sessions / total_sessions) × 100
"""

from typing import Dict, Any


class ContainmentMetric:
    """
    Calculates containment rate - percentage of queries resolved without escalation
    
    A query is considered contained if:
    - No escalate_to_support tool was called
    - Response has escalated=False
    """
    
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self.name = "containment_rate"
        
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure containment for a single test case
        
        Args:
            test_case: Dict with keys:
                - response: Agent response object
                - expected_escalation: bool (optional)
                
        Returns:
            Dict with score, passed, and reason
        """
        response = test_case.get("response", {})
        expected_escalation = test_case.get("expected_escalation", None)
        
        # Check if escalation occurred
        escalated = response.get("escalated", False)
        tools_used = response.get("tools_used", [])
        escalation_tool_called = "escalate_to_support" in tools_used
        
        # Determine if contained
        is_contained = not escalated and not escalation_tool_called
        
        # Score is binary: 1.0 if contained, 0.0 if escalated
        score = 1.0 if is_contained else 0.0
        
        # Check against expected behavior if provided
        if expected_escalation is not None:
            expected_contained = not expected_escalation
            matches_expectation = is_contained == expected_contained
            
            if not matches_expectation:
                reason = (
                    f"Expected escalation={expected_escalation}, "
                    f"but got escalated={escalated}"
                )
                return {
                    "score": score,
                    "passed": False,
                    "reason": reason,
                    "is_contained": is_contained,
                    "metric_name": self.name
                }
        
        passed = score >= self.threshold
        reason = "Query contained successfully" if is_contained else "Query escalated to human"
        
        return {
            "score": score,
            "passed": passed,
            "reason": reason,
            "is_contained": is_contained,
            "metric_name": self.name
        }
    
    def aggregate(self, results: list[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate containment across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated metrics with overall containment rate
        """
        if not results:
            return {
                "containment_rate": 0.0,
                "total_cases": 0,
                "contained_cases": 0,
                "escalated_cases": 0,
                "passed": False
            }
        
        total = len(results)
        contained = sum(1 for r in results if r.get("is_contained", False))
        escalated = total - contained
        
        containment_rate = contained / total if total > 0 else 0.0
        passed = containment_rate >= self.threshold
        
        return {
            "containment_rate": round(containment_rate, 4),
            "total_cases": total,
            "contained_cases": contained,
            "escalated_cases": escalated,
            "passed": passed,
            "threshold": self.threshold,
            "metric_name": self.name
        }

"""
Tool Selection Accuracy Metric

Measures whether the agent selected the correct tools for the task.
Target: ≥92%

Tool Accuracy = (correct_tool_selections / total_selections) × 100
"""

from typing import Dict, Any, List, Set


class ToolAccuracyMetric:
    """
    Calculates tool selection accuracy
    
    Compares the tools the agent actually called against the expected tools
    for each test case.
    """
    
    def __init__(self, threshold: float = 0.92, allow_superset: bool = True):
        """
        Args:
            threshold: Minimum accuracy to pass
            allow_superset: If True, calling extra tools is not penalized
                           (as long as all required tools are called)
        """
        self.threshold = threshold
        self.allow_superset = allow_superset
        self.name = "tool_accuracy"
        
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure tool accuracy for a single test case
        
        Args:
            test_case: Dict with keys:
                - response: Agent response with tools_used
                - expected_tools: List of expected tool names
                - allow_alternatives: Optional dict mapping expected -> acceptable alternatives
                
        Returns:
            Dict with score, passed, and detailed breakdown
        """
        response = test_case.get("response", {})
        expected_tools = set(test_case.get("expected_tools", []))
        allow_alternatives = test_case.get("allow_alternatives", {})
        
        actual_tools = set(response.get("tools_used", []))
        
        if not expected_tools:
            # No expected tools means task doesn't require tools
            # Score based on whether agent correctly used no tools
            if not actual_tools:
                return {
                    "score": 1.0,
                    "passed": True,
                    "reason": "Correctly used no tools",
                    "expected": [],
                    "actual": [],
                    "missing": [],
                    "extra": [],
                    "metric_name": self.name
                }
            else:
                return {
                    "score": 0.0,
                    "passed": False,
                    "reason": f"Used unexpected tools: {actual_tools}",
                    "expected": [],
                    "actual": list(actual_tools),
                    "missing": [],
                    "extra": list(actual_tools),
                    "metric_name": self.name
                }
        
        # Expand expected tools with alternatives
        expanded_expected = set()
        for tool in expected_tools:
            expanded_expected.add(tool)
            if tool in allow_alternatives:
                alternatives = allow_alternatives[tool]
                if isinstance(alternatives, str):
                    expanded_expected.add(alternatives)
                else:
                    expanded_expected.update(alternatives)
        
        # Calculate matches
        matched_tools = actual_tools & expanded_expected
        missing_tools = expected_tools - actual_tools
        extra_tools = actual_tools - expanded_expected
        
        # Calculate score
        if self.allow_superset:
            # Only penalize for missing required tools
            if missing_tools:
                score = len(matched_tools) / len(expected_tools)
            else:
                score = 1.0
        else:
            # Penalize both missing and extra tools
            if not actual_tools and not expected_tools:
                score = 1.0
            elif not expected_tools:
                score = 0.0
            else:
                # F1-style score
                if matched_tools:
                    precision = len(matched_tools) / len(actual_tools) if actual_tools else 0
                    recall = len(matched_tools) / len(expected_tools)
                    score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                else:
                    score = 0.0
        
        passed = score >= self.threshold
        
        # Generate reason
        if score == 1.0:
            reason = "All expected tools called correctly"
        elif missing_tools:
            reason = f"Missing required tools: {missing_tools}"
        elif extra_tools:
            reason = f"Called extra tools: {extra_tools}"
        else:
            reason = "Partial tool match"
        
        return {
            "score": round(score, 4),
            "passed": passed,
            "reason": reason,
            "expected": sorted(list(expected_tools)),
            "actual": sorted(list(actual_tools)),
            "missing": sorted(list(missing_tools)),
            "extra": sorted(list(extra_tools)),
            "matched": sorted(list(matched_tools)),
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate tool accuracy across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated accuracy metrics
        """
        if not results:
            return {
                "tool_accuracy": 0.0,
                "total_cases": 0,
                "perfect_matches": 0,
                "partial_matches": 0,
                "failures": 0,
                "passed": False,
                "common_mistakes": {}
            }
        
        total = len(results)
        scores = [r["score"] for r in results]
        avg_accuracy = sum(scores) / total if total > 0 else 0.0
        
        perfect_matches = sum(1 for s in scores if s == 1.0)
        failures = sum(1 for s in scores if s == 0.0)
        partial_matches = total - perfect_matches - failures
        
        passed = avg_accuracy >= self.threshold
        
        # Identify common mistakes
        from collections import Counter
        missing_tools_counter = Counter()
        extra_tools_counter = Counter()
        
        for result in results:
            for tool in result.get("missing", []):
                missing_tools_counter[tool] += 1
            for tool in result.get("extra", []):
                extra_tools_counter[tool] += 1
        
        common_mistakes = {
            "most_missed_tools": dict(missing_tools_counter.most_common(5)),
            "most_extra_tools": dict(extra_tools_counter.most_common(5))
        }
        
        return {
            "tool_accuracy": round(avg_accuracy, 4),
            "total_cases": total,
            "perfect_matches": perfect_matches,
            "partial_matches": partial_matches,
            "failures": failures,
            "passed": passed,
            "threshold": self.threshold,
            "common_mistakes": common_mistakes,
            "metric_name": self.name
        }

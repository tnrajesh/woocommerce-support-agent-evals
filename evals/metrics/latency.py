"""
Latency Metric

Measures response time performance.
Target: p95 ≤ 3.0 seconds
"""

from typing import Dict, Any, List
import numpy as np


class LatencyMetric:
    """
    Calculates latency metrics (mean, p50, p95, p99)
    """
    
    def __init__(self, p95_threshold: float = 3.0):
        self.p95_threshold = p95_threshold
        self.name = "latency"
        
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract latency from a single test case
        
        Args:
            test_case: Dict with keys:
                - response: Response object with latency_ms
                - latency_ms: Direct latency value (alternative)
                
        Returns:
            Dict with latency value
        """
        response = test_case.get("response", {})
        latency_ms = response.get("latency_ms") or test_case.get("latency_ms", 0)
        latency_sec = latency_ms / 1000.0
        
        return {
            "latency_ms": latency_ms,
            "latency_sec": round(latency_sec, 3),
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate latency statistics across multiple test cases
        
        Args:
            results: List of individual latency measurements
            
        Returns:
            Aggregated latency statistics
        """
        if not results:
            return {
                "mean_latency_sec": 0.0,
                "median_latency_sec": 0.0,
                "p95_latency_sec": 0.0,
                "p99_latency_sec": 0.0,
                "min_latency_sec": 0.0,
                "max_latency_sec": 0.0,
                "passed": False,
                "total_cases": 0
            }
        
        latencies_sec = [r["latency_sec"] for r in results]
        latencies_array = np.array(latencies_sec)
        
        mean_latency = float(np.mean(latencies_array))
        median_latency = float(np.median(latencies_array))
        p95_latency = float(np.percentile(latencies_array, 95))
        p99_latency = float(np.percentile(latencies_array, 99))
        min_latency = float(np.min(latencies_array))
        max_latency = float(np.max(latencies_array))
        
        passed = p95_latency <= self.p95_threshold
        
        # Count violations
        violations = sum(1 for lat in latencies_sec if lat > self.p95_threshold)
        
        return {
            "mean_latency_sec": round(mean_latency, 3),
            "median_latency_sec": round(median_latency, 3),
            "p95_latency_sec": round(p95_latency, 3),
            "p99_latency_sec": round(p99_latency, 3),
            "min_latency_sec": round(min_latency, 3),
            "max_latency_sec": round(max_latency, 3),
            "passed": passed,
            "threshold_p95": self.p95_threshold,
            "total_cases": len(results),
            "violations": violations,
            "metric_name": self.name
        }

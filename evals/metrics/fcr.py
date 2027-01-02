"""
First Contact Resolution (FCR) Metric

Measures whether the customer's issue was resolved on the first interaction.
Target: ≥70%

FCR = (first_contact_resolutions / total_sessions) × 100

A session is considered FCR_FAILURE if the same user contacts again
about the same issue category within 24 hours.
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from collections import defaultdict


class FCRMetric:
    """
    Calculates First Contact Resolution (FCR) rate
    
    Tracks whether customers need to contact support multiple times
    for the same issue category within 24 hours.
    """
    
    def __init__(self, threshold: float = 0.70, window_hours: int = 24):
        self.threshold = threshold
        self.window_hours = window_hours
        self.name = "fcr_rate"
        
        # In-memory session tracker for evaluation
        # Structure: {user_id: [(timestamp, issue_category), ...]}
        self.session_history: Dict[str, List[tuple]] = defaultdict(list)
        
    def _get_issue_category(self, tools_used: List[str]) -> str:
        """
        Infer issue category from tools called
        
        Matches the logic in api/fcr_tracker.py
        """
        if not tools_used:
            return "general_inquiry"
        
        # Priority-based categorization (same as production)
        if "create_refund" in tools_used:
            return "refund"
        elif "escalate_to_support" in tools_used:
            return "escalation"
        elif "get_downloads_by_email" in tools_used or "regenerate_download_link" in tools_used:
            return "download"
        elif "track_order_shipment" in tools_used:
            return "tracking"
        elif "create_return_request" in tools_used:
            return "return"
        elif "get_order_by_id" in tools_used or "get_order_by_email" in tools_used:
            return "order_status"
        elif "check_payment_status" in tools_used:
            return "payment"
        elif "vector_search_faq" in tools_used:
            return "faq"
        elif "apply_coupon" in tools_used:
            return "coupon"
        else:
            return "general_inquiry"
    
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure FCR for a single test case
        
        Args:
            test_case: Dict with keys:
                - user_id: Unique user identifier
                - response: Agent response object
                - timestamp: Interaction timestamp (optional)
                
        Returns:
            Dict with score and FCR status
        """
        user_id = test_case.get("user_id", "unknown")
        response = test_case.get("response", {})
        timestamp = test_case.get("timestamp", datetime.now())
        
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        # Get issue category
        tools_used = response.get("tools_used", [])
        issue_category = self._get_issue_category(tools_used)
        
        # Check for repeat contact
        is_fcr_failure = False
        window_start = timestamp - timedelta(hours=self.window_hours)
        
        # Look for same user + same category within window
        for prev_timestamp, prev_category in self.session_history[user_id]:
            if prev_category == issue_category and window_start <= prev_timestamp < timestamp:
                is_fcr_failure = True
                break
        
        # Record this session
        self.session_history[user_id].append((timestamp, issue_category))
        
        # Clean old entries (optional optimization)
        cutoff = timestamp - timedelta(hours=self.window_hours * 2)
        self.session_history[user_id] = [
            (ts, cat) for ts, cat in self.session_history[user_id]
            if ts > cutoff
        ]
        
        # Score is binary: 1.0 if FCR success, 0.0 if FCR failure
        score = 0.0 if is_fcr_failure else 1.0
        
        return {
            "score": score,
            "is_fcr_failure": is_fcr_failure,
            "issue_category": issue_category,
            "user_id": user_id,
            "timestamp": timestamp.isoformat(),
            "metric_name": self.name
        }
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate FCR across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated FCR metrics with category breakdown
        """
        if not results:
            return {
                "fcr_rate": 0.0,
                "total_sessions": 0,
                "fcr_successes": 0,
                "fcr_failures": 0,
                "passed": False,
                "repeat_categories": {}
            }
        
        total = len(results)
        fcr_failures = sum(1 for r in results if r.get("is_fcr_failure", False))
        fcr_successes = total - fcr_failures
        
        fcr_rate = fcr_successes / total if total > 0 else 0.0
        passed = fcr_rate >= self.threshold
        
        # Category breakdown for repeat contacts
        repeat_categories = defaultdict(int)
        for result in results:
            if result.get("is_fcr_failure", False):
                category = result.get("issue_category", "unknown")
                repeat_categories[category] += 1
        
        return {
            "fcr_rate": round(fcr_rate, 4),
            "total_sessions": total,
            "fcr_successes": fcr_successes,
            "fcr_failures": fcr_failures,
            "passed": passed,
            "threshold": self.threshold,
            "repeat_categories": dict(repeat_categories),
            "metric_name": self.name
        }
    
    def reset(self):
        """Reset session history (useful for test isolation)"""
        self.session_history.clear()

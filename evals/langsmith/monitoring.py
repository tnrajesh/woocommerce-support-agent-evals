"""
LangSmith Monitoring & Alerting

Monitor production metrics and set up alerts for regressions.
"""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta


class MetricsMonitor:
    """
    Monitor metrics and set up alerts in LangSmith
    
    Example:
        monitor = MetricsMonitor()
        
        # Set up alert for empathy score drop
        monitor.create_alert(
            name="empathy-drop",
            metric="empathy_score",
            threshold=0.60,
            condition="less_than",
            actions=["email", "slack"]
        )
        
        # Get recent metrics
        metrics = monitor.get_recent_metrics(hours=24)
        print(f"Avg empathy: {metrics['empathy_avg']}")
    """
    
    def __init__(self, project_name: Optional[str] = None):
        self.project_name = project_name or os.getenv("LANGCHAIN_PROJECT", "woo-evals-test")
        self.enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
        
        if self.enabled:
            try:
                from langsmith import Client
                self.client = Client(api_key=os.getenv("LANGCHAIN_API_KEY"))
            except ImportError:
                print("Warning: langsmith not installed")
                self.enabled = False
    
    def get_recent_metrics(
        self,
        hours: int = 24,
        metrics: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get metrics from recent runs
        
        Args:
            hours: Hours to look back
            metrics: Specific metrics to fetch (None = all)
            
        Returns:
            Aggregated metrics
        """
        if not self.enabled:
            return {}
        
        try:
            # Get runs from last N hours
            since = datetime.now() - timedelta(hours=hours)
            
            runs = list(self.client.list_runs(
                project_name=self.project_name,
                start_time=since,
                limit=1000
            ))
            
            # Aggregate metrics
            # This is simplified - actual implementation would extract
            # metrics from run feedback/evaluations
            
            return {
                "total_runs": len(runs),
                "period_hours": hours,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Failed to get metrics: {e}")
            return {}
    
    def create_alert(
        self,
        name: str,
        metric: str,
        threshold: float,
        condition: str = "less_than",
        actions: Optional[List[str]] = None
    ) -> bool:
        """
        Create an alert rule
        
        Args:
            name: Alert name
            metric: Metric to monitor
            threshold: Threshold value
            condition: "less_than" or "greater_than"
            actions: Actions to take ["email", "slack", "webhook"]
            
        Returns:
            Success status
        """
        print(f"Alert '{name}' configured: {metric} {condition} {threshold}")
        print(f"Actions: {actions or ['log']}")
        print("Note: Actual alert creation requires LangSmith API (not in free tier)")
        
        # Store alert configuration locally
        alert_config = {
            "name": name,
            "metric": metric,
            "threshold": threshold,
            "condition": condition,
            "actions": actions or ["log"],
            "created_at": datetime.now().isoformat()
        }
        
        # Save to local alerts file
        alerts_file = "config/langsmith_alerts.json"
        os.makedirs("config", exist_ok=True)
        
        import json
        alerts = []
        if os.path.exists(alerts_file):
            with open(alerts_file, 'r') as f:
                alerts = json.load(f)
        
        alerts.append(alert_config)
        
        with open(alerts_file, 'w') as f:
            json.dump(alerts, f, indent=2)
        
        print(f"✅ Alert configuration saved to {alerts_file}")
        return True
    
    def check_alerts(self, current_metrics: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Check if any alerts should fire based on current metrics
        
        Args:
            current_metrics: Current metric values
            
        Returns:
            List of triggered alerts
        """
        alerts_file = "config/langsmith_alerts.json"
        if not os.path.exists(alerts_file):
            return []
        
        import json
        with open(alerts_file, 'r') as f:
            alerts = json.load(f)
        
        triggered = []
        
        for alert in alerts:
            metric_name = alert["metric"]
            threshold = alert["threshold"]
            condition = alert["condition"]
            
            if metric_name not in current_metrics:
                continue
            
            current_value = current_metrics[metric_name]
            
            # Check condition
            should_trigger = False
            if condition == "less_than" and current_value < threshold:
                should_trigger = True
            elif condition == "greater_than" and current_value > threshold:
                should_trigger = True
            
            if should_trigger:
                triggered.append({
                    "alert_name": alert["name"],
                    "metric": metric_name,
                    "current_value": current_value,
                    "threshold": threshold,
                    "condition": condition,
                    "actions": alert.get("actions", ["log"])
                })
        
        return triggered
    
    def get_cost_metrics(self, hours: int = 24) -> Dict[str, Any]:
        """
        Get cost metrics from recent runs
        
        Args:
            hours: Hours to look back
            
        Returns:
            Cost breakdown
        """
        if not self.enabled:
            return {"error": "LangSmith not enabled"}
        
        try:
            since = datetime.now() - timedelta(hours=hours)
            
            runs = list(self.client.list_runs(
                project_name=self.project_name,
                start_time=since,
                limit=1000
            ))
            
            # Calculate costs
            # This would extract token usage and calculate costs
            # Simplified version:
            
            return {
                "total_runs": len(runs),
                "period_hours": hours,
                "estimated_cost_usd": len(runs) * 0.02,  # Rough estimate
                "avg_cost_per_run": 0.02
            }
            
        except Exception as e:
            print(f"Failed to get cost metrics: {e}")
            return {"error": str(e)}

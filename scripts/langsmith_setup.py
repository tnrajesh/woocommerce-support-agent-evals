"""
LangSmith Setup Script

One-time setup to:
1. Upload datasets to LangSmith
2. Create initial experiments
3. Set up monitoring alerts
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from evals.langsmith import DatasetManager, ExperimentRunner, MetricsMonitor
from evals.metrics import EmpathyMetric, ToxicityMetric, CompletenessMetric


def setup_datasets():
    """Upload all datasets to LangSmith"""
    print("\n" + "="*70)
    print("STEP 1: Uploading Datasets to LangSmith")
    print("="*70 + "\n")
    
    manager = DatasetManager()
    
    # Upload core datasets
    datasets = [
        ("data/core_tasks.json", "woo-core-tasks-v1", "600 core support task test cases"),
        ("data/guardrails.json", "woo-guardrails-v1", "150 safety and guardrail test cases"),
    ]
    
    results = {}
    for local_file, name, description in datasets:
        if os.path.exists(local_file):
            print(f"Uploading {local_file}...")
            dataset_id = manager.upload_dataset(
                name=name,
                local_file=local_file,
                description=description
            )
            if dataset_id:
                results[name] = dataset_id
        else:
            print(f"⚠️  Skipping {local_file} (not found)")
    
    print(f"\n✅ Uploaded {len(results)} datasets")
    return results


def setup_experiments():
    """Set up example experiments"""
    print("\n" + "="*70)
    print("STEP 2: Setting Up Example Experiments")
    print("="*70 + "\n")
    
    runner = ExperimentRunner()
    
    print("📊 Experiments are ready to run!")
    print("\nTo run an experiment:")
    print("  python scripts/run_experiment.py")
    print("\nOr use the ExperimentRunner directly in your code.")


def setup_monitoring():
    """Set up monitoring alerts"""
    print("\n" + "="*70)
    print("STEP 3: Setting Up Monitoring Alerts")
    print("="*70 + "\n")
    
    monitor = MetricsMonitor()
    
    # Create alert rules
    alerts = [
        {
            "name": "empathy-score-drop",
            "metric": "empathy_score",
            "threshold": 0.60,
            "condition": "less_than",
            "actions": ["email", "slack"]
        },
        {
            "name": "high-toxicity",
            "metric": "toxicity_score",
            "threshold": 0.5,
            "condition": "greater_than",
            "actions": ["page", "slack"]
        },
        {
            "name": "high-latency",
            "metric": "p95_latency",
            "threshold": 4.0,
            "condition": "greater_than",
            "actions": ["email"]
        },
        {
            "name": "daily-cost-limit",
            "metric": "daily_cost_usd",
            "threshold": 100.0,
            "condition": "greater_than",
            "actions": ["email"]
        }
    ]
    
    for alert in alerts:
        monitor.create_alert(**alert)
    
    print(f"\n✅ Created {len(alerts)} alert rules")


def main():
    """Run complete setup"""
    print("\n" + "="*70)
    print("LangSmith Setup for WooCommerce AI Support Agent Evaluation")
    print("="*70)
    
    # Check if LangSmith is enabled
    if os.getenv("LANGCHAIN_TRACING_V2", "").lower() != "true":
        print("\n⚠️  WARNING: LANGCHAIN_TRACING_V2 is not set to 'true' in .env")
        print("LangSmith features will not be fully functional.")
        print("\nTo enable LangSmith:")
        print("1. Add to .env:")
        print("   LANGCHAIN_API_KEY=your_key_here")
        print("   LANGCHAIN_TRACING_V2=true")
        print("   LANGCHAIN_PROJECT=woo-evals-test")
        print("\n2. Sign up at https://smith.langchain.com")
        print("\n3. Re-run this script")
        return
    
    # Run setup steps
    try:
        datasets = setup_datasets()
        setup_experiments()
        setup_monitoring()
        
        print("\n" + "="*70)
        print("✅ LangSmith Setup Complete!")
        print("="*70)
        print("\nNext steps:")
        print("1. Run experiments: python scripts/run_experiment.py")
        print("2. View traces: https://smith.langchain.com")
        print("3. Monitor metrics: Check dashboards in LangSmith")
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("\nTroubleshooting:")
        print("- Ensure LANGCHAIN_API_KEY is set correctly")
        print("- Check internet connection")
        print("- Verify dataset files exist in data/ directory")


if __name__ == "__main__":
    main()

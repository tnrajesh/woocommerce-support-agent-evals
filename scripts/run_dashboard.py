"""
Quick script to generate test data and launch dashboard
"""

import subprocess
import sys
from pathlib import Path


def main():
    """Run tests and launch dashboard"""
    
    print("=" * 70)
    print("WooCommerce AI Agent Evaluation - Dashboard Launcher")
    print("=" * 70)
    
    # Check if metrics exist
    metrics_file = Path("reports/aggregated_metrics.json")
    
    if not metrics_file.exists():
        print("\n⚠️  No metrics data found. Generating sample data...\n")
        
        print("Step 1: Running tests...")
        result = subprocess.run([
            sys.executable, "-m", "pytest",
            "tests/",
            "--json-report",
            "--json-report-file=reports/pytest_report.json",
            "-v"
        ])
        
        if result.returncode != 0:
            print("\n⚠️  Tests failed or no tests found. Continuing anyway...\n")
        
        print("\nStep 2: Aggregating metrics...")
        result = subprocess.run([
            sys.executable, "-m", "evals.pipelines.report_generator",
            "--input-dir", "reports",
            "--output", "reports/aggregated_metrics.json",
            "--output-html", "reports/evaluation_report.html"
        ])
        
        if result.returncode != 0:
            print("\n❌ Failed to aggregate metrics. Please run tests manually.\n")
            return
    else:
        print("\n✅ Metrics data found!\n")
    
    print("=" * 70)
    print("Launching Streamlit Dashboard...")
    print("=" * 70)
    print("\n📊 Dashboard will open in your browser at http://localhost:8501\n")
    print("Press Ctrl+C to stop the dashboard\n")
    
    # Launch dashboard
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "dashboard/app.py",
        "--server.port=8501"
    ])


if __name__ == "__main__":
    main()

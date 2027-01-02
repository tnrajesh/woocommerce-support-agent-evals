"""
Regression detection for evaluation metrics

Compares current metrics against baseline to detect performance degradation.
"""

import json
import argparse
from pathlib import Path
from typing import Dict, Any
from evals.config import get_config


def load_baseline(baseline_path: Path) -> Dict[str, Any]:
    """
    Load baseline metrics from file
    
    Args:
        baseline_path: Path to baseline JSON file
        
    Returns:
        Baseline metrics dictionary
    """
    if not baseline_path.exists():
        print(f"Warning: Baseline file not found at {baseline_path}")
        return {}
    
    with open(baseline_path, 'r') as f:
        return json.load(f)


def check_regression(
    current_metrics: Dict[str, Any],
    baseline_metrics: Dict[str, Any],
    thresholds: Dict[str, float] = None
) -> Dict[str, Any]:
    """
    Check for regressions by comparing current metrics to baseline
    
    Args:
        current_metrics: Current evaluation metrics
        baseline_metrics: Baseline metrics to compare against
        thresholds: Optional custom regression thresholds
        
    Returns:
        Regression report dictionary
    """
    config = get_config()
    
    # Default thresholds from config
    if thresholds is None:
        thresholds = {
            "containment_rate": config.regression_containment_drop,
            "fcr_rate": config.regression_fcr_drop,
            "latency_p95": config.regression_latency_increase,
            "hallucination_rate": config.regression_hallucination_increase,
            "answer_correctness": 0.05,  # 5% drop
            "tool_accuracy": 0.05,  # 5% drop
            "faithfulness": 0.03,  # 3% drop
        }
    
    regressions = []
    improvements = []
    stable = []
    
    comparison = {}
    
    # Compare each metric
    for metric_name in ["containment_rate", "fcr_rate", "answer_correctness", 
                        "tool_accuracy", "faithfulness", "latency_p95"]:
        current_data = current_metrics.get("metrics", {}).get(metric_name, {})
        baseline_data = baseline_metrics.get("metrics", {}).get(metric_name, {})
        
        if not current_data or not baseline_data:
            continue
        
        current_val = current_data.get("mean", 0.0)
        baseline_val = baseline_data.get("mean", 0.0)
        
        if baseline_val == 0:
            continue
        
        # Calculate change
        if metric_name == "latency_p95":
            # Lower is better for latency
            change_pct = ((current_val - baseline_val) / baseline_val) * 100
            is_regression = change_pct > (thresholds.get(metric_name, 0.15) * 100)
            is_improvement = change_pct < -5.0  # 5% improvement
        else:
            # Higher is better for other metrics
            change_pct = ((current_val - baseline_val) / baseline_val) * 100
            is_regression = change_pct < -(thresholds.get(metric_name, 0.05) * 100)
            is_improvement = change_pct > 5.0  # 5% improvement
        
        comparison[metric_name] = {
            "current": current_val,
            "baseline": baseline_val,
            "change": change_pct,
            "regression": is_regression,
            "improvement": is_improvement,
            "threshold": thresholds.get(metric_name, 0.05)
        }
        
        if is_regression:
            regressions.append({
                "metric": metric_name,
                "current": current_val,
                "baseline": baseline_val,
                "change_pct": change_pct,
                "threshold": thresholds.get(metric_name, 0.05)
            })
        elif is_improvement:
            improvements.append({
                "metric": metric_name,
                "current": current_val,
                "baseline": baseline_val,
                "change_pct": change_pct
            })
        else:
            stable.append(metric_name)
    
    # Generate report
    report = {
        "timestamp": current_metrics.get("timestamp"),
        "regressions_detected": len(regressions),
        "improvements_detected": len(improvements),
        "stable_metrics": len(stable),
        "regressions": regressions,
        "improvements": improvements,
        "stable": stable,
        "metrics": comparison,
        "passed": len(regressions) == 0
    }
    
    return report


def print_regression_report(report: Dict[str, Any]):
    """
    Print regression report to console
    
    Args:
        report: Regression report dictionary
    """
    print("\n" + "="*80)
    print("REGRESSION CHECK REPORT")
    print("="*80)
    
    if report["regressions_detected"] == 0:
        print("\n✅ NO REGRESSIONS DETECTED")
    else:
        print(f"\n❌ {report['regressions_detected']} REGRESSION(S) DETECTED")
    
    print(f"\n📊 Summary:")
    print(f"   Regressions: {report['regressions_detected']}")
    print(f"   Improvements: {report['improvements_detected']}")
    print(f"   Stable: {report['stable_metrics']}")
    
    if report["regressions"]:
        print("\n⚠️  Regressions:")
        for reg in report["regressions"]:
            print(f"\n   {reg['metric']}:")
            print(f"      Current:   {reg['current']:.4f}")
            print(f"      Baseline:  {reg['baseline']:.4f}")
            print(f"      Change:    {reg['change_pct']:+.2f}%")
            print(f"      Threshold: {reg['threshold']*100:.1f}%")
    
    if report["improvements"]:
        print("\n✨ Improvements:")
        for imp in report["improvements"]:
            print(f"\n   {imp['metric']}:")
            print(f"      Current:  {imp['current']:.4f}")
            print(f"      Baseline: {imp['baseline']:.4f}")
            print(f"      Change:   {imp['change_pct']:+.2f}%")
    
    if report["stable"]:
        print(f"\n📌 Stable metrics: {', '.join(report['stable'])}")
    
    print("\n" + "="*80 + "\n")


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(description="Check for metric regressions")
    parser.add_argument("--current", type=Path, required=True, help="Current metrics JSON")
    parser.add_argument("--baseline", type=Path, required=True, help="Baseline metrics JSON")
    parser.add_argument("--output", type=Path, default=Path("reports/regression_report.json"), 
                       help="Output report path")
    parser.add_argument("--threshold-file", type=Path, help="Optional custom thresholds JSON")
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    # Load metrics
    with open(args.current, 'r') as f:
        current_metrics = json.load(f)
    
    baseline_metrics = load_baseline(args.baseline)
    
    # Load custom thresholds if provided
    thresholds = None
    if args.threshold_file and args.threshold_file.exists():
        with open(args.threshold_file, 'r') as f:
            thresholds = json.load(f)
    
    # Check for regressions
    report = check_regression(current_metrics, baseline_metrics, thresholds)
    
    # Print report
    if args.verbose:
        print_regression_report(report)
    
    # Write report
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"Regression report written to: {args.output}")
    
    # Exit with error code if regressions detected
    if not report["passed"]:
        print("\n❌ Regressions detected - CI should fail")
        exit(1)
    else:
        print("\n✅ No regressions - CI passed")
        exit(0)


if __name__ == "__main__":
    main()

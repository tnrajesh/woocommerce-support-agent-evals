"""
Compare Evaluation Runs with Statistical Significance

Compares two evaluation runs using confidence intervals to determine
if performance differences are statistically significant.

Usage:
    python scripts/compare_evaluations.py \
        --baseline reports/baseline_metrics.json \
        --candidate reports/new_metrics.json \
        --output reports/comparison.json
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.utils.confidence_intervals import (
    ConfidenceInterval,
    compare_metrics_with_ci,
    calculate_ci_for_metric
)


def load_metrics(metrics_file: Path) -> Dict[str, Any]:
    """Load aggregated metrics from JSON file"""
    with open(metrics_file, 'r') as f:
        return json.load(f)


def extract_ci_from_metrics(metrics: Dict[str, Any], metric_name: str) -> ConfidenceInterval:
    """Extract confidence interval from metrics data"""
    metric_data = metrics.get("metrics", {}).get(metric_name, {})
    ci_data = metric_data.get("confidence_interval")
    
    if ci_data:
        return ConfidenceInterval(
            point_estimate=ci_data["point_estimate"],
            lower_bound=ci_data["lower_bound"],
            upper_bound=ci_data["upper_bound"],
            confidence_level=ci_data["confidence_level"],
            sample_size=ci_data["sample_size"],
            margin_of_error=ci_data["margin_of_error"],
            method=ci_data["method"],
            interpretation=ci_data["interpretation"]
        )
    else:
        # Create CI from mean only (no bounds available)
        mean_val = metric_data.get("mean", 0.0)
        return ConfidenceInterval(
            point_estimate=mean_val,
            lower_bound=mean_val,
            upper_bound=mean_val,
            confidence_level=0.95,
            sample_size=metric_data.get("count", 0),
            margin_of_error=0.0,
            method="point_estimate_only",
            interpretation="No confidence interval available"
        )


def compare_evaluations(
    baseline_metrics: Dict[str, Any],
    candidate_metrics: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Compare two evaluation runs
    
    Args:
        baseline_metrics: Baseline evaluation metrics
        candidate_metrics: Candidate evaluation metrics
        
    Returns:
        Comparison results with statistical significance
    """
    # Get all metric names
    baseline_metric_names = set(baseline_metrics.get("metrics", {}).keys())
    candidate_metric_names = set(candidate_metrics.get("metrics", {}).keys())
    common_metrics = baseline_metric_names & candidate_metric_names
    
    comparisons = []
    
    for metric_name in sorted(common_metrics):
        baseline_ci = extract_ci_from_metrics(baseline_metrics, metric_name)
        candidate_ci = extract_ci_from_metrics(candidate_metrics, metric_name)
        
        comparison = compare_metrics_with_ci(
            metric1=candidate_ci,
            metric2=baseline_ci,
            metric_name=metric_name
        )
        
        comparisons.append(comparison)
    
    # Summary statistics
    total_metrics = len(comparisons)
    significantly_better = sum(
        1 for c in comparisons 
        if c["statistically_significant"] and c["difference"] > 0
    )
    significantly_worse = sum(
        1 for c in comparisons 
        if c["statistically_significant"] and c["difference"] < 0
    )
    no_significant_change = total_metrics - significantly_better - significantly_worse
    
    # Determine overall recommendation
    if significantly_better > significantly_worse:
        overall = "IMPROVEMENT"
        decision = f"Candidate shows improvement in {significantly_better} metric(s)"
    elif significantly_worse > significantly_better:
        overall = "REGRESSION"
        decision = f"Candidate shows regression in {significantly_worse} metric(s)"
    else:
        overall = "NO SIGNIFICANT CHANGE"
        decision = "No significant performance difference detected"
    
    return {
        "baseline": {
            "timestamp": baseline_metrics.get("timestamp"),
            "total_tests": baseline_metrics.get("total_tests", 0)
        },
        "candidate": {
            "timestamp": candidate_metrics.get("timestamp"),
            "total_tests": candidate_metrics.get("total_tests", 0)
        },
        "overall_assessment": overall,
        "decision": decision,
        "summary": {
            "total_metrics_compared": total_metrics,
            "significantly_better": significantly_better,
            "significantly_worse": significantly_worse,
            "no_significant_change": no_significant_change
        },
        "metric_comparisons": comparisons
    }


def generate_comparison_report(comparison: Dict[str, Any]) -> str:
    """Generate human-readable comparison report"""
    lines = []
    
    lines.append("=" * 80)
    lines.append("EVALUATION COMPARISON REPORT")
    lines.append("=" * 80)
    lines.append("")
    
    # Overall assessment
    lines.append(f"Overall Assessment: {comparison['overall_assessment']}")
    lines.append(f"Decision: {comparison['decision']}")
    lines.append("")
    
    # Summary
    summary = comparison["summary"]
    lines.append("SUMMARY")
    lines.append("-" * 80)
    lines.append(f"Total Metrics Compared: {summary['total_metrics_compared']}")
    lines.append(f"Significantly Better: {summary['significantly_better']}")
    lines.append(f"Significantly Worse: {summary['significantly_worse']}")
    lines.append(f"No Significant Change: {summary['no_significant_change']}")
    lines.append("")
    
    # Baseline vs Candidate info
    lines.append("EVALUATION DETAILS")
    lines.append("-" * 80)
    baseline = comparison["baseline"]
    candidate = comparison["candidate"]
    lines.append(f"Baseline:")
    lines.append(f"  Timestamp: {baseline['timestamp']}")
    lines.append(f"  Total Tests: {baseline['total_tests']}")
    lines.append(f"Candidate:")
    lines.append(f"  Timestamp: {candidate['timestamp']}")
    lines.append(f"  Total Tests: {candidate['total_tests']}")
    lines.append("")
    
    # Detailed comparisons
    lines.append("DETAILED METRIC COMPARISONS")
    lines.append("-" * 80)
    
    # Group by significance
    comparisons = comparison["metric_comparisons"]
    
    # Significantly better
    better = [c for c in comparisons if c["statistically_significant"] and c["difference"] > 0]
    if better:
        lines.append("\n✅ SIGNIFICANTLY IMPROVED:")
        for comp in better:
            lines.append(f"\n  {comp['metric_name'].replace('_', ' ').title()}")
            lines.append(f"    Baseline: {comp['metric2_estimate']:.3f} {comp['metric2_ci']}")
            lines.append(f"    Candidate: {comp['metric1_estimate']:.3f} {comp['metric1_ci']}")
            lines.append(f"    Difference: +{comp['difference']:.3f}")
            lines.append(f"    Conclusion: {comp['conclusion']}")
    
    # Significantly worse
    worse = [c for c in comparisons if c["statistically_significant"] and c["difference"] < 0]
    if worse:
        lines.append("\n❌ SIGNIFICANTLY REGRESSED:")
        for comp in worse:
            lines.append(f"\n  {comp['metric_name'].replace('_', ' ').title()}")
            lines.append(f"    Baseline: {comp['metric2_estimate']:.3f} {comp['metric2_ci']}")
            lines.append(f"    Candidate: {comp['metric1_estimate']:.3f} {comp['metric1_ci']}")
            lines.append(f"    Difference: {comp['difference']:.3f}")
            lines.append(f"    Conclusion: {comp['conclusion']}")
    
    # No significant change
    no_change = [c for c in comparisons if not c["statistically_significant"]]
    if no_change:
        lines.append("\n➖ NO SIGNIFICANT CHANGE:")
        for comp in no_change:
            lines.append(f"\n  {comp['metric_name'].replace('_', ' ').title()}")
            lines.append(f"    Baseline: {comp['metric2_estimate']:.3f} {comp['metric2_ci']}")
            lines.append(f"    Candidate: {comp['metric1_estimate']:.3f} {comp['metric1_ci']}")
            lines.append(f"    Difference: {comp['difference']:+.3f}")
            lines.append(f"    Conclusion: {comp['conclusion']}")
    
    lines.append("")
    lines.append("=" * 80)
    lines.append("END OF COMPARISON REPORT")
    lines.append("=" * 80)
    
    return "\n".join(lines)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Compare two evaluation runs with statistical significance"
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        required=True,
        help="Path to baseline aggregated metrics JSON"
    )
    parser.add_argument(
        "--candidate",
        type=Path,
        required=True,
        help="Path to candidate aggregated metrics JSON"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/comparison.json"),
        help="Output path for comparison results"
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "both"],
        default="both",
        help="Output format"
    )
    
    args = parser.parse_args()
    
    # Check if files exist
    if not args.baseline.exists():
        print(f"❌ Error: Baseline metrics file not found: {args.baseline}")
        sys.exit(1)
    
    if not args.candidate.exists():
        print(f"❌ Error: Candidate metrics file not found: {args.candidate}")
        sys.exit(1)
    
    print("=" * 80)
    print("Evaluation Comparison with Statistical Significance")
    print("=" * 80)
    print(f"Baseline: {args.baseline}")
    print(f"Candidate: {args.candidate}")
    print("")
    
    # Load metrics
    baseline_metrics = load_metrics(args.baseline)
    candidate_metrics = load_metrics(args.candidate)
    
    # Compare
    comparison = compare_evaluations(baseline_metrics, candidate_metrics)
    
    # Output
    if args.format in ["text", "both"]:
        report_text = generate_comparison_report(comparison)
        print(report_text)
        
        # Save text report
        text_output = args.output.parent / f"{args.output.stem}_report.txt"
        text_output.parent.mkdir(parents=True, exist_ok=True)
        with open(text_output, 'w') as f:
            f.write(report_text)
        print(f"\nText report saved to: {text_output}")
    
    if args.format in ["json", "both"]:
        # Save JSON
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, 'w') as f:
            json.dump(comparison, f, indent=2)
        print(f"JSON comparison saved to: {args.output}")
    
    # Exit code based on result
    if comparison["overall_assessment"] == "REGRESSION":
        print("\n⚠️  WARNING: Regressions detected!")
        sys.exit(1)
    elif comparison["overall_assessment"] == "IMPROVEMENT":
        print("\n✅ Improvements detected!")
        sys.exit(0)
    else:
        print("\n➖ No significant changes detected")
        sys.exit(0)


if __name__ == "__main__":
    main()

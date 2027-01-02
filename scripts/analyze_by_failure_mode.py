"""
Analyze Metrics by Failure Mode with Confidence Intervals

Shows performance breakdown by failure mode to identify weak spots.

Usage:
    python scripts/analyze_by_failure_mode.py \
        --metrics reports/aggregated_metrics.json \
        --output reports/failure_mode_analysis.txt
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.utils.helpers import safe_divide


def analyze_by_failure_mode(metrics: Dict[str, Any]) -> str:
    """
    Generate failure mode analysis report
    
    Args:
        metrics: Aggregated metrics dictionary
        
    Returns:
        Human-readable report string
    """
    lines = []
    
    lines.append("=" * 80)
    lines.append("FAILURE MODE ANALYSIS")
    lines.append("=" * 80)
    lines.append(f"Generated: {metrics.get('timestamp')}")
    lines.append("")
    
    # Overall summary
    lines.append("OVERALL PERFORMANCE")
    lines.append("-" * 80)
    overall_metrics = metrics.get("metrics", {})
    for metric_name, metric_data in overall_metrics.items():
        if isinstance(metric_data, dict):
            mean = metric_data.get("mean", 0.0)
            count = metric_data.get("count", 0)
            ci = metric_data.get("confidence_interval")
            
            if ci:
                lines.append(
                    f"{metric_name.replace('_', ' ').title()}: "
                    f"{mean:.3f} [{ci['lower_bound']:.3f}, {ci['upper_bound']:.3f}] "
                    f"(n={count})"
                )
            else:
                lines.append(
                    f"{metric_name.replace('_', ' ').title()}: "
                    f"{mean:.3f} (n={count})"
                )
    lines.append("")
    
    # Failure mode breakdown
    by_failure_mode = metrics.get("by_failure_mode", {})
    
    if not by_failure_mode:
        lines.append("No failure mode data available.")
        lines.append("Ensure your tests include 'failure_mode' in metadata.")
        return "\n".join(lines)
    
    lines.append("BREAKDOWN BY FAILURE MODE")
    lines.append("=" * 80)
    lines.append("")
    
    # Sort failure modes by test count
    sorted_modes = sorted(
        by_failure_mode.items(),
        key=lambda x: x[1].get("tests", 0),
        reverse=True
    )
    
    for failure_mode, fm_data in sorted_modes:
        lines.append(f"FAILURE MODE: {failure_mode.upper()}")
        lines.append("-" * 80)
        
        # Test statistics
        total_tests = fm_data.get("tests", 0)
        passed = fm_data.get("passed", 0)
        failed = fm_data.get("failed", 0)
        pass_rate = safe_divide(passed, total_tests)
        
        lines.append(f"Total Tests: {total_tests}")
        lines.append(f"Passed: {passed} ({pass_rate:.1%})")
        lines.append(f"Failed: {failed}")
        lines.append("")
        
        # Metrics for this failure mode
        fm_metrics = fm_data.get("metrics", {})
        
        if not fm_metrics:
            lines.append("No metric data available for this failure mode.")
            lines.append("")
            continue
        
        lines.append("Metrics:")
        for metric_name, metric_data in fm_metrics.items():
            mean = metric_data.get("mean", 0.0)
            count = metric_data.get("count", 0)
            ci = metric_data.get("confidence_interval")
            
            # Overall comparison
            overall_mean = overall_metrics.get(metric_name, {}).get("mean", 0.0)
            diff = mean - overall_mean
            diff_symbol = "+" if diff >= 0 else ""
            
            if ci:
                ci_lower = ci["lower_bound"]
                ci_upper = ci["upper_bound"]
                sample_size = ci["sample_size"]
                
                # Flag small samples
                sample_warning = " ⚠️ SMALL SAMPLE" if sample_size < 30 else ""
                
                # Flag significant deviations from overall
                significant_deviation = ""
                if abs(diff) > 0.1:  # 10% difference
                    if diff < -0.1:
                        significant_deviation = " 🔴 UNDERPERFORMING"
                    elif diff > 0.1:
                        significant_deviation = " 🟢 OUTPERFORMING"
                
                lines.append(
                    f"  {metric_name.replace('_', ' ').title()}: "
                    f"{mean:.3f} [{ci_lower:.3f}, {ci_upper:.3f}] "
                    f"(n={count}, overall {diff_symbol}{diff:.3f})"
                    f"{sample_warning}{significant_deviation}"
                )
            else:
                lines.append(
                    f"  {metric_name.replace('_', ' ').title()}: "
                    f"{mean:.3f} (n={count}, overall {diff_symbol}{diff:.3f})"
                )
        
        lines.append("")
    
    # Summary and recommendations
    lines.append("=" * 80)
    lines.append("INSIGHTS & RECOMMENDATIONS")
    lines.append("=" * 80)
    lines.append("")
    
    insights = generate_insights(by_failure_mode, overall_metrics)
    for insight in insights:
        lines.append(f"• {insight}")
    
    lines.append("")
    lines.append("=" * 80)
    
    return "\n".join(lines)


def generate_insights(
    by_failure_mode: Dict[str, Any],
    overall_metrics: Dict[str, Any]
) -> List[str]:
    """
    Generate insights from failure mode analysis
    
    Args:
        by_failure_mode: Failure mode data
        overall_metrics: Overall metrics
        
    Returns:
        List of insight strings
    """
    insights = []
    
    # Check for failure modes with small sample sizes
    small_sample_modes = []
    for mode, data in by_failure_mode.items():
        if data.get("tests", 0) < 20:
            small_sample_modes.append((mode, data.get("tests", 0)))
    
    if small_sample_modes:
        insights.append(
            f"Small sample sizes detected: "
            f"{', '.join([f'{m} (n={n})' for m, n in small_sample_modes])}. "
            f"Add more test cases for reliable metrics."
        )
    
    # Check for failure modes with low pass rates
    low_pass_modes = []
    for mode, data in by_failure_mode.items():
        pass_rate = safe_divide(data.get("passed", 0), data.get("tests", 0))
        if pass_rate < 0.7:
            low_pass_modes.append((mode, pass_rate))
    
    if low_pass_modes:
        insights.append(
            f"Low pass rates: "
            f"{', '.join([f'{m} ({r:.1%})' for m, r in low_pass_modes])}. "
            f"These failure modes need attention."
        )
    
    # Check for failure modes with significantly worse metrics
    underperforming = []
    for mode, fm_data in by_failure_mode.items():
        fm_metrics = fm_data.get("metrics", {})
        for metric_name, metric_data in fm_metrics.items():
            fm_mean = metric_data.get("mean", 0.0)
            overall_mean = overall_metrics.get(metric_name, {}).get("mean", 0.0)
            diff = fm_mean - overall_mean
            
            # Check if significantly worse (>15% below overall)
            if diff < -0.15:
                underperforming.append((mode, metric_name, diff))
    
    if underperforming:
        insights.append("Significant underperformance detected:")
        for mode, metric, diff in underperforming:
            insights.append(
                f"  - {mode}: {metric.replace('_', ' ')} is {abs(diff):.1%} below overall"
            )
    
    # Check for failure modes with significantly better metrics
    outperforming = []
    for mode, fm_data in by_failure_mode.items():
        fm_metrics = fm_data.get("metrics", {})
        for metric_name, metric_data in fm_metrics.items():
            fm_mean = metric_data.get("mean", 0.0)
            overall_mean = overall_metrics.get(metric_name, {}).get("mean", 0.0)
            diff = fm_mean - overall_mean
            
            # Check if significantly better (>15% above overall)
            if diff > 0.15:
                outperforming.append((mode, metric_name, diff))
    
    if outperforming:
        insights.append("Strong performance in:")
        for mode, metric, diff in outperforming:
            insights.append(
                f"  - {mode}: {metric.replace('_', ' ')} is {diff:.1%} above overall"
            )
    
    # Check for missing failure modes
    total_tests = sum(data.get("tests", 0) for data in by_failure_mode.values())
    if len(by_failure_mode) < 5:
        insights.append(
            f"Only {len(by_failure_mode)} failure modes detected. "
            f"Consider adding more diverse test cases covering shipping, returns, "
            f"account, product, technical, and payment issues."
        )
    
    # General recommendation
    if not insights:
        insights.append(
            "All failure modes show consistent performance. "
            "Continue monitoring and add more test cases to maintain coverage."
        )
    
    return insights


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Analyze metrics by failure mode with confidence intervals"
    )
    parser.add_argument(
        "--metrics",
        type=Path,
        required=True,
        help="Path to aggregated metrics JSON file"
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output file for report (optional, prints to stdout if not provided)"
    )
    
    args = parser.parse_args()
    
    # Check if metrics file exists
    if not args.metrics.exists():
        print(f"❌ Error: Metrics file not found: {args.metrics}")
        sys.exit(1)
    
    # Load metrics
    with open(args.metrics, 'r') as f:
        metrics = json.load(f)
    
    # Generate report
    report = analyze_by_failure_mode(metrics)
    
    # Output
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, 'w') as f:
            f.write(report)
        print(f"Report saved to: {args.output}")
    else:
        print(report)


if __name__ == "__main__":
    main()

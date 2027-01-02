#!/usr/bin/env python3
"""
Drift Detection Script

Compares current evaluation results against a baseline to detect drift.
Can be run locally or in CI/CD pipeline.

Usage:
    python scripts/check_drift.py --baseline baselines/baseline_latest.json --current results/eval_latest.json
    python scripts/check_drift.py --baseline-dir baselines/ --current results/eval_latest.json --days 7
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.utils.drift_detection import (
    analyze_evaluation_drift,
    get_drift_summary,
    DriftThresholds,
    DriftSeverity
)


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: Path):
    """Save JSON file"""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def find_baseline_in_timewindow(
    baseline_dir: Path,
    days_back: int
) -> Optional[Path]:
    """Find most recent baseline within time window"""
    cutoff = datetime.now() - timedelta(days=days_back)
    
    candidates = []
    for filepath in baseline_dir.glob("*.json"):
        mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
        if mtime >= cutoff:
            candidates.append((mtime, filepath))
    
    if not candidates:
        return None
    
    # Return most recent
    candidates.sort(reverse=True)
    return candidates[0][1]


def format_drift_result(result) -> str:
    """Format single drift result for display"""
    severity_icons = {
        DriftSeverity.BLOCKER: "🔴 BLOCKER",
        DriftSeverity.CRITICAL: "🟠 CRITICAL",
        DriftSeverity.WARNING: "🟡 WARNING",
        DriftSeverity.NONE: "🟢 OK"
    }
    
    icon = severity_icons.get(result.severity, "⚪")
    
    lines = [
        f"{icon} {result.metric_name}",
        f"  Baseline: {result.baseline_value:.4f}",
        f"  Current:  {result.current_value:.4f}",
        f"  Change:   {result.change_percent*100:+.2f}%"
    ]
    
    if result.p_value is not None:
        lines.append(f"  P-value:  {result.p_value:.4f}")
    
    if result.message:
        lines.append(f"  {result.message}")
    
    return "\n".join(lines)


def print_drift_report(
    drift_results,
    summary: Dict[str, Any],
    baseline_path: Path,
    current_path: Path
):
    """Print formatted drift detection report"""
    print("\n" + "="*70)
    print("DRIFT DETECTION REPORT")
    print("="*70)
    print(f"\nBaseline: {baseline_path}")
    print(f"Current:  {current_path}")
    print(f"\n{'-'*70}")
    print(f"Metrics Checked:    {summary['total_metrics_checked']}")
    print(f"Metrics with Drift: {summary['metrics_with_drift']}")
    print(f"Drift Rate:         {summary['drift_rate']*100:.1f}%")
    print(f"\nSeverity Breakdown:")
    print(f"  🔴 Blocker:  {summary['severity_counts']['blocker']}")
    print(f"  🟠 Critical: {summary['severity_counts']['critical']}")
    print(f"  🟡 Warning:  {summary['severity_counts']['warning']}")
    print(f"  🟢 OK:       {summary['severity_counts']['none']}")
    
    # Show drifted metrics
    drifted = [r for r in drift_results if r.drift_detected]
    if drifted:
        print(f"\n{'-'*70}")
        print("DRIFTED METRICS:")
        print(f"{'-'*70}")
        
        # Group by severity
        for severity in [DriftSeverity.BLOCKER, DriftSeverity.CRITICAL, DriftSeverity.WARNING]:
            severity_results = [r for r in drifted if r.severity == severity]
            if severity_results:
                for result in severity_results:
                    print(f"\n{format_drift_result(result)}")
    
    print(f"\n{'='*70}")
    print(f"RECOMMENDATION: {summary['recommendation']}")
    print("="*70)
    
    if summary['recommendation'] == 'DO_NOT_DEPLOY':
        print("\n❌ BLOCKER drift detected - do NOT deploy to production!")
        print("   Investigate root cause and fix before proceeding.")
    elif summary['recommendation'] == 'INVESTIGATE':
        print("\n⚠️  CRITICAL drift detected - investigate before deployment")
        print("   Review drifted metrics and determine if acceptable.")
    elif summary['recommendation'] == 'REVIEW':
        print("\n⚠️  Some metrics drifted - review changes")
        print("   Minor drift detected, likely acceptable but worth reviewing.")
    else:
        print("\n✅ No significant drift detected - safe to proceed")


def main():
    parser = argparse.ArgumentParser(
        description="Detect drift in evaluation metrics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compare against specific baseline
  python scripts/check_drift.py --baseline baselines/baseline_2024_01.json --current results/eval_latest.json
  
  # Use most recent baseline from last 7 days
  python scripts/check_drift.py --baseline-dir baselines/ --current results/eval_latest.json --days 7
  
  # Custom thresholds
  python scripts/check_drift.py --baseline baselines/baseline.json --current results/eval.json --warning 0.03 --critical 0.07
  
  # Save detailed results
  python scripts/check_drift.py --baseline baselines/baseline.json --current results/eval.json --output results/drift_report.json
        """
    )
    
    # Input files
    parser.add_argument(
        '--baseline',
        type=Path,
        help='Path to baseline evaluation results JSON'
    )
    parser.add_argument(
        '--baseline-dir',
        type=Path,
        help='Directory to search for baseline (alternative to --baseline)'
    )
    parser.add_argument(
        '--current',
        type=Path,
        required=True,
        help='Path to current evaluation results JSON'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='When using --baseline-dir, look back this many days (default: 7)'
    )
    
    # Thresholds
    parser.add_argument(
        '--warning',
        type=float,
        default=0.05,
        help='Warning threshold for metric degradation (default: 0.05 = 5%%)'
    )
    parser.add_argument(
        '--critical',
        type=float,
        default=0.10,
        help='Critical threshold for metric degradation (default: 0.10 = 10%%)'
    )
    parser.add_argument(
        '--blocker',
        type=float,
        default=0.20,
        help='Blocker threshold for metric degradation (default: 0.20 = 20%%)'
    )
    
    # Output
    parser.add_argument(
        '--output',
        type=Path,
        help='Save detailed results to JSON file'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress detailed output (only show recommendation)'
    )
    parser.add_argument(
        '--fail-on-blocker',
        action='store_true',
        help='Exit with code 2 if blocker drift detected'
    )
    parser.add_argument(
        '--fail-on-critical',
        action='store_true',
        help='Exit with code 1 if critical or blocker drift detected'
    )
    
    args = parser.parse_args()
    
    # Determine baseline file
    if args.baseline:
        baseline_path = args.baseline
        if not baseline_path.exists():
            print(f"Error: Baseline file not found: {baseline_path}", file=sys.stderr)
            sys.exit(1)
    elif args.baseline_dir:
        baseline_path = find_baseline_in_timewindow(args.baseline_dir, args.days)
        if not baseline_path:
            print(f"Error: No baseline found in {args.baseline_dir} from last {args.days} days", 
                  file=sys.stderr)
            sys.exit(1)
        print(f"Using baseline: {baseline_path}")
    else:
        print("Error: Must specify either --baseline or --baseline-dir", file=sys.stderr)
        parser.print_help()
        sys.exit(1)
    
    # Check current file exists
    if not args.current.exists():
        print(f"Error: Current results file not found: {args.current}", file=sys.stderr)
        sys.exit(1)
    
    # Load data
    try:
        baseline_data = load_json(baseline_path)
        current_data = load_json(args.current)
    except Exception as e:
        print(f"Error loading JSON files: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Configure thresholds
    thresholds = DriftThresholds(
        warning_threshold=args.warning,
        critical_threshold=args.critical,
        blocker_threshold=args.blocker
    )
    
    # Analyze drift
    drift_results = analyze_evaluation_drift(baseline_data, current_data, thresholds)
    summary = get_drift_summary(drift_results)
    
    # Print report
    if not args.quiet:
        print_drift_report(drift_results, summary, baseline_path, args.current)
    else:
        print(f"Recommendation: {summary['recommendation']}")
    
    # Save detailed results if requested
    if args.output:
        detailed_results = {
            'baseline_file': str(baseline_path),
            'current_file': str(args.current),
            'timestamp': datetime.now().isoformat(),
            'thresholds': {
                'warning': args.warning,
                'critical': args.critical,
                'blocker': args.blocker
            },
            'summary': summary,
            'drift_results': [
                {
                    'metric_name': r.metric_name,
                    'drift_detected': r.drift_detected,
                    'severity': r.severity.value,
                    'baseline_value': r.baseline_value,
                    'current_value': r.current_value,
                    'change_percent': r.change_percent,
                    'statistical_test': r.statistical_test,
                    'p_value': r.p_value,
                    'message': r.message
                }
                for r in drift_results
            ]
        }
        save_json(detailed_results, args.output)
        print(f"\nDetailed results saved to: {args.output}")
    
    # Exit codes for CI/CD integration
    if args.fail_on_blocker and summary['has_blocker_drift']:
        sys.exit(2)
    elif args.fail_on_critical and (summary['has_critical_drift'] or summary['has_blocker_drift']):
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()

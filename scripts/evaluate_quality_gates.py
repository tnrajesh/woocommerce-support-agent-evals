"""
Quality Gate Evaluation Script

Evaluates metrics against quality gates and generates Go/No-Go report.
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.quality_gates import evaluate_quality_gates, QualityGateEvaluator


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Evaluate quality gates and generate Go/No-Go report"
    )
    parser.add_argument(
        "--metrics",
        type=Path,
        default=Path("reports/aggregated_metrics.json"),
        help="Path to aggregated metrics JSON file"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports"),
        help="Output directory for reports"
    )
    parser.add_argument(
        "--format",
        choices=["text", "json", "both"],
        default="both",
        help="Output format"
    )
    parser.add_argument(
        "--fail-on-warning",
        action="store_true",
        help="Exit with error code if any warnings"
    )
    
    args = parser.parse_args()
    
    # Check if metrics file exists
    if not args.metrics.exists():
        print(f"❌ Error: Metrics file not found: {args.metrics}")
        print("\nPlease run tests first:")
        print("  pytest tests/ --json-report")
        print("  python -m evals.pipelines.report_generator --input-dir reports --output reports/aggregated_metrics.json")
        sys.exit(1)
    
    print("=" * 80)
    print("Quality Gate Evaluation")
    print("=" * 80)
    print(f"Metrics file: {args.metrics}")
    print(f"Output directory: {args.output}")
    print("")
    
    # Evaluate
    report = evaluate_quality_gates(args.metrics, args.output)
    
    # Print report
    evaluator = QualityGateEvaluator()
    
    if args.format in ["text", "both"]:
        print(evaluator.generate_report_text(report))
    
    if args.format == "json":
        print(evaluator.generate_report_json(report))
    
    # Determine exit code
    if report.blocker_failures > 0:
        print("\n❌ DEPLOYMENT BLOCKED - Blocker failures detected")
        sys.exit(1)
    elif report.critical_failures > 0:
        print("\n⚠️  DEPLOYMENT NOT RECOMMENDED - Critical failures detected")
        sys.exit(2)
    elif args.fail_on_warning and report.warning_failures > 0:
        print("\n⚠️  WARNINGS DETECTED - Failing due to --fail-on-warning flag")
        sys.exit(3)
    else:
        print(f"\n✅ {report.decision}")
        sys.exit(0)


if __name__ == "__main__":
    main()

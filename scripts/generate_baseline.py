#!/usr/bin/env python3
"""
Baseline Generation Script

Creates a baseline file from evaluation results for drift detection.

Usage:
    python scripts/generate_baseline.py --input results/eval_latest.json --output baselines/baseline_2024_01.json
    python scripts/generate_baseline.py --input-dir results/ --output-dir baselines/ --aggregate
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
import numpy as np


def load_json(filepath: Path) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: Path):
    """Save JSON file"""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def aggregate_results(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Aggregate multiple evaluation results into a single baseline.
    Uses median values for robustness.
    """
    if not results:
        raise ValueError("No results to aggregate")
    
    if len(results) == 1:
        return results[0]
    
    # Aggregate overall metrics
    overall_metrics = {}
    first_result = results[0]
    
    if 'overall_metrics' in first_result:
        for metric_name in first_result['overall_metrics'].keys():
            values = [
                r['overall_metrics'][metric_name] 
                for r in results 
                if 'overall_metrics' in r and metric_name in r['overall_metrics']
            ]
            if values:
                overall_metrics[metric_name] = float(np.median(values))
    
    # Aggregate per-failure-mode metrics
    by_failure_mode = {}
    
    if 'by_failure_mode' in first_result:
        for mode_name in first_result['by_failure_mode'].keys():
            mode_metrics = {}
            for metric_name in first_result['by_failure_mode'][mode_name].keys():
                values = [
                    r['by_failure_mode'][mode_name][metric_name]
                    for r in results
                    if 'by_failure_mode' in r 
                    and mode_name in r['by_failure_mode']
                    and metric_name in r['by_failure_mode'][mode_name]
                ]
                if values:
                    mode_metrics[metric_name] = float(np.median(values))
            
            if mode_metrics:
                by_failure_mode[mode_name] = mode_metrics
    
    return {
        'overall_metrics': overall_metrics,
        'by_failure_mode': by_failure_mode,
        'metadata': {
            'created_at': datetime.now().isoformat(),
            'source_files': len(results),
            'aggregation_method': 'median'
        }
    }


def extract_baseline_data(full_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract just the metrics needed for drift detection.
    Removes test cases and other unnecessary data.
    """
    baseline = {
        'overall_metrics': full_results.get('overall_metrics', {}),
        'by_failure_mode': {},
        'metadata': {
            'created_at': datetime.now().isoformat(),
            'source': 'evaluation_results'
        }
    }
    
    # Extract per-failure-mode metrics if available
    if 'by_failure_mode' in full_results:
        for mode_name, mode_data in full_results['by_failure_mode'].items():
            if isinstance(mode_data, dict):
                # Extract just the metric values
                baseline['by_failure_mode'][mode_name] = {
                    k: v for k, v in mode_data.items()
                    if isinstance(v, (int, float)) and not k.startswith('_')
                }
    
    return baseline


def main():
    parser = argparse.ArgumentParser(
        description="Generate baseline from evaluation results",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create baseline from single evaluation
  python scripts/generate_baseline.py --input results/eval_2024_01_15.json --output baselines/baseline_2024_01.json
  
  # Aggregate multiple evaluations into robust baseline
  python scripts/generate_baseline.py --input-dir results/ --output baselines/baseline_aggregated.json --aggregate --days 7
  
  # Create timestamped baseline
  python scripts/generate_baseline.py --input results/eval_latest.json --output-dir baselines/ --timestamp
        """
    )
    
    # Input
    parser.add_argument(
        '--input',
        type=Path,
        help='Single evaluation results file'
    )
    parser.add_argument(
        '--input-dir',
        type=Path,
        help='Directory with multiple evaluation results (alternative to --input)'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=7,
        help='When using --input-dir, include files from last N days (default: 7)'
    )
    
    # Output
    parser.add_argument(
        '--output',
        type=Path,
        help='Output baseline file path'
    )
    parser.add_argument(
        '--output-dir',
        type=Path,
        help='Output directory (alternative to --output, generates filename)'
    )
    parser.add_argument(
        '--timestamp',
        action='store_true',
        help='Add timestamp to output filename'
    )
    
    # Aggregation
    parser.add_argument(
        '--aggregate',
        action='store_true',
        help='Aggregate multiple files using median values'
    )
    parser.add_argument(
        '--min-files',
        type=int,
        default=3,
        help='Minimum files required for aggregation (default: 3)'
    )
    
    args = parser.parse_args()
    
    # Validate input arguments
    if not args.input and not args.input_dir:
        print("Error: Must specify either --input or --input-dir", file=sys.stderr)
        parser.print_help()
        sys.exit(1)
    
    if not args.output and not args.output_dir:
        print("Error: Must specify either --output or --output-dir", file=sys.stderr)
        parser.print_help()
        sys.exit(1)
    
    # Load input data
    results = []
    
    if args.input:
        if not args.input.exists():
            print(f"Error: Input file not found: {args.input}", file=sys.stderr)
            sys.exit(1)
        
        try:
            results.append(load_json(args.input))
            print(f"Loaded: {args.input}")
        except Exception as e:
            print(f"Error loading {args.input}: {e}", file=sys.stderr)
            sys.exit(1)
    
    elif args.input_dir:
        if not args.input_dir.exists():
            print(f"Error: Input directory not found: {args.input_dir}", file=sys.stderr)
            sys.exit(1)
        
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=args.days)
        
        for filepath in sorted(args.input_dir.glob("*.json")):
            mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
            if mtime >= cutoff:
                try:
                    results.append(load_json(filepath))
                    print(f"Loaded: {filepath}")
                except Exception as e:
                    print(f"Warning: Could not load {filepath}: {e}", file=sys.stderr)
        
        if not results:
            print(f"Error: No valid JSON files found in {args.input_dir} from last {args.days} days",
                  file=sys.stderr)
            sys.exit(1)
        
        print(f"\nFound {len(results)} evaluation result(s)")
    
    # Check minimum files for aggregation
    if args.aggregate and len(results) < args.min_files:
        print(f"Warning: Only {len(results)} file(s) found, but --min-files is {args.min_files}",
              file=sys.stderr)
        print("Proceeding anyway, but results may be less robust", file=sys.stderr)
    
    # Process data
    if args.aggregate and len(results) > 1:
        print(f"\nAggregating {len(results)} result(s) using median values...")
        baseline_data = aggregate_results(results)
    else:
        baseline_data = extract_baseline_data(results[0])
    
    # Determine output path
    if args.output:
        output_path = args.output
    else:
        # Generate filename
        if args.timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"baseline_{timestamp}.json"
        else:
            filename = "baseline_latest.json"
        
        output_path = args.output_dir / filename
    
    # Save baseline
    try:
        save_json(baseline_data, output_path)
        print(f"\n✅ Baseline saved to: {output_path}")
        
        # Print summary
        if 'overall_metrics' in baseline_data:
            print(f"\nOverall metrics: {len(baseline_data['overall_metrics'])}")
            for metric, value in baseline_data['overall_metrics'].items():
                print(f"  {metric}: {value:.4f}")
        
        if 'by_failure_mode' in baseline_data:
            print(f"\nFailure modes: {len(baseline_data['by_failure_mode'])}")
            for mode in baseline_data['by_failure_mode'].keys():
                metric_count = len(baseline_data['by_failure_mode'][mode])
                print(f"  {mode}: {metric_count} metrics")
        
    except Exception as e:
        print(f"Error saving baseline: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

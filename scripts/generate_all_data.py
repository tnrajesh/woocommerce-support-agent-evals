"""
Generate all test case datasets

This script generates test cases and saves them to data/ folder.
Supports generating limited datasets for quick testing.

Usage:
    # Generate all 1,500 test cases (default)
    python scripts/generate_all_data.py

    # Generate limited dataset for quick testing (10% of each category)
    python scripts/generate_all_data.py --limit 0.1

    # Generate specific number per category
    python scripts/generate_all_data.py --limit-count 50

    # Generate only specific categories
    python scripts/generate_all_data.py --categories core guardrails

    # Quick smoke test (5 samples per category)
    python scripts/generate_all_data.py --quick
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.datasets import (
    generate_core_task_datasets,
    generate_guardrail_datasets,
    generate_multi_turn_datasets,
    generate_edge_case_datasets,
    generate_multilang_datasets,
    generate_store_type_datasets
)


# Default counts for each category
DEFAULT_COUNTS = {
    'core': 600,
    'guardrails': 150,
    'multi_turn': 300,
    'edge': 300,
    'multilang': 100,
    'store_types': 50
}


def generate_limited_sample(full_dataset, limit_count):
    """
    Generate limited sample from full dataset
    
    Args:
        full_dataset: Full dataset list
        limit_count: Number of samples to keep
    
    Returns:
        Limited dataset
    """
    if limit_count >= len(full_dataset):
        return full_dataset
    
    # Take evenly distributed samples
    step = len(full_dataset) / limit_count
    indices = [int(i * step) for i in range(limit_count)]
    return [full_dataset[i] for i in indices]


def main():
    """Generate all datasets with flexible options"""
    
    parser = argparse.ArgumentParser(
        description="Generate test case datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate all 1,500 test cases
  python scripts/generate_all_data.py

  # Generate 10% of each category (quick test)
  python scripts/generate_all_data.py --limit 0.1

  # Generate 50 samples per category
  python scripts/generate_all_data.py --limit-count 50

  # Generate only core tasks and guardrails
  python scripts/generate_all_data.py --categories core guardrails

  # Quick smoke test (5 samples per category)
  python scripts/generate_all_data.py --quick

  # Custom counts per category
  python scripts/generate_all_data.py --core 100 --guardrails 30 --multi-turn 50
        """
    )
    
    parser.add_argument(
        '--limit',
        type=float,
        help='Limit as percentage (0.0-1.0). E.g., 0.1 = 10%% of each category'
    )
    parser.add_argument(
        '--limit-count',
        type=int,
        help='Limit as absolute count per category. E.g., 50 = 50 samples from each'
    )
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Quick mode: generate 5 samples per category for smoke testing'
    )
    parser.add_argument(
        '--categories',
        nargs='+',
        choices=['core', 'guardrails', 'multi_turn', 'edge', 'multilang', 'store_types'],
        help='Generate only specific categories'
    )
    
    # Individual category counts
    parser.add_argument('--core', type=int, help='Number of core task cases')
    parser.add_argument('--guardrails', type=int, help='Number of guardrail cases')
    parser.add_argument('--multi-turn', type=int, help='Number of multi-turn cases')
    parser.add_argument('--edge', type=int, help='Number of edge cases')
    parser.add_argument('--multilang', type=int, help='Number of multilang cases')
    parser.add_argument('--store-types', type=int, help='Number of store type cases')
    
    args = parser.parse_args()
    
    # Determine counts for each category
    counts = DEFAULT_COUNTS.copy()
    
    if args.quick:
        counts = {k: 5 for k in counts.keys()}
    elif args.limit:
        counts = {k: max(1, int(v * args.limit)) for k, v in counts.items()}
    elif args.limit_count:
        counts = {k: min(args.limit_count, v) for k, v in counts.items()}
    
    # Override with individual counts if specified
    if args.core: counts['core'] = args.core
    if args.guardrails: counts['guardrails'] = args.guardrails
    if getattr(args, 'multi_turn', None): counts['multi_turn'] = args.multi_turn
    if args.edge: counts['edge'] = args.edge
    if args.multilang: counts['multilang'] = args.multilang
    if getattr(args, 'store_types', None): counts['store_types'] = args.store_types
    
    # Filter categories if specified
    if args.categories:
        counts = {k: v for k, v in counts.items() if k in args.categories}
    
    print("=" * 70)
    print("Generating Test Case Datasets")
    print("=" * 70)
    
    if args.quick:
        print("\n🚀 QUICK MODE: Generating 5 samples per category for smoke testing")
    elif args.limit or args.limit_count:
        print(f"\n📊 LIMITED MODE: Generating subset of test cases")
    else:
        print("\n📦 FULL MODE: Generating all 1,500 test cases")
    
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    
    generated = {}
    
    # Generate each category
    if 'core' in counts:
        print(f"\n1. Generating Core Tasks ({counts['core']} cases)...")
        full_dataset = generate_core_task_datasets()
        generated['core_tasks'] = generate_limited_sample(full_dataset, counts['core'])
        print(f"   ✅ Generated {len(generated['core_tasks'])} core task test cases")
    
    if 'guardrails' in counts:
        print(f"\n2. Generating Guardrails ({counts['guardrails']} cases)...")
        full_dataset = generate_guardrail_datasets()
        generated['guardrails'] = generate_limited_sample(full_dataset, counts['guardrails'])
        print(f"   ✅ Generated {len(generated['guardrails'])} guardrail test cases")
    
    if 'multi_turn' in counts:
        print(f"\n3. Generating Multi-Turn Conversations ({counts['multi_turn']} cases)...")
        full_dataset = generate_multi_turn_datasets()
        generated['multi_turn'] = generate_limited_sample(full_dataset, counts['multi_turn'])
        print(f"   ✅ Generated {len(generated['multi_turn'])} multi-turn test cases")
    
    if 'edge' in counts:
        print(f"\n4. Generating Edge Cases ({counts['edge']} cases)...")
        full_dataset = generate_edge_case_datasets()
        generated['edge_cases'] = generate_limited_sample(full_dataset, counts['edge'])
        print(f"   ✅ Generated {len(generated['edge_cases'])} edge case test cases")
    
    if 'multilang' in counts:
        print(f"\n5. Generating Multi-Language Cases ({counts['multilang']} cases)...")
        full_dataset = generate_multilang_datasets()
        generated['multilang'] = generate_limited_sample(full_dataset, counts['multilang'])
        print(f"   ✅ Generated {len(generated['multilang'])} multi-language test cases")
    
    if 'store_types' in counts:
        print(f"\n6. Generating Store Type Cases ({counts['store_types']} cases)...")
        full_dataset = generate_store_type_datasets()
        generated['store_types'] = generate_limited_sample(full_dataset, counts['store_types'])
        print(f"   ✅ Generated {len(generated['store_types'])} store type test cases")
    
    # Calculate total
    total = sum(len(dataset) for dataset in generated.values())
    
    print("\n" + "=" * 70)
    print(f"✅ Successfully generated {total} total test cases!")
    print("=" * 70)
    
    print("\nData saved to:")
    for name, dataset in generated.items():
        print(f"  • data/{name}.json ({len(dataset)} cases)")
    
    print("\nNext steps:")
    print("  1. Run tests: pytest tests/ -v")
    print("  2. View dashboard: streamlit run dashboard/app.py")
    
    if args.quick:
        print("\n💡 Tip: Remove --quick flag to generate full dataset (1,500 cases)")
    elif args.limit or args.limit_count:
        print("\n💡 Tip: Run without --limit to generate full dataset (1,500 cases)")


if __name__ == "__main__":
    main()

"""
Generate all test case datasets

This script generates all 1,500 test cases and saves them to data/ folder.
"""

import sys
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


def main():
    """Generate all datasets"""
    
    print("=" * 70)
    print("Generating All Test Case Datasets")
    print("=" * 70)
    
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    
    print("\n1. Generating Core Tasks (600 cases)...")
    core_tasks = generate_core_task_datasets()
    print(f"   ✅ Generated {len(core_tasks)} core task test cases")
    
    print("\n2. Generating Guardrails (150 cases)...")
    guardrails = generate_guardrail_datasets()
    print(f"   ✅ Generated {len(guardrails)} guardrail test cases")
    
    print("\n3. Generating Multi-Turn Conversations (300 cases)...")
    multi_turn = generate_multi_turn_datasets()
    print(f"   ✅ Generated {len(multi_turn)} multi-turn test cases")
    
    print("\n4. Generating Edge Cases (300 cases)...")
    edge_cases = generate_edge_case_datasets()
    print(f"   ✅ Generated {len(edge_cases)} edge case test cases")
    
    print("\n5. Generating Multi-Language Cases (100 cases)...")
    multilang = generate_multilang_datasets()
    print(f"   ✅ Generated {len(multilang)} multi-language test cases")
    
    print("\n6. Generating Store Type Cases (50 cases)...")
    store_types = generate_store_type_datasets()
    print(f"   ✅ Generated {len(store_types)} store type test cases")
    
    # Calculate total
    total = len(core_tasks) + len(guardrails) + len(multi_turn) + len(edge_cases) + len(multilang) + len(store_types)
    
    print("\n" + "=" * 70)
    print(f"✅ Successfully generated {total} total test cases!")
    print("=" * 70)
    
    print("\nData saved to:")
    print("  • data/core_tasks.json (600 cases)")
    print("  • data/guardrails.json (150 cases)")
    print("  • data/multi_turn.json (300 cases)")
    print("  • data/edge_cases.json (300 cases)")
    print("  • data/multilang.json (100 cases)")
    print("  • data/store_types.json (50 cases)")
    
    print("\nNext steps:")
    print("  1. Run tests: pytest tests/ -v")
    print("  2. View dashboard: streamlit run dashboard/app.py")


if __name__ == "__main__":
    main()

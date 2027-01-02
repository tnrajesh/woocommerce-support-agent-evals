"""
Master Dataset Generator

Generates all 1,500 test cases across all categories.
"""

from pathlib import Path
from evals.datasets.core_tasks import generate_core_task_datasets
from evals.datasets.guardrails import generate_guardrail_datasets
from evals.datasets.multi_turn import generate_multi_turn_datasets
from evals.datasets.edge_cases import generate_edge_case_datasets
from evals.datasets.multilang import generate_multilang_datasets
from evals.datasets.store_types import generate_store_type_datasets


def generate_all_datasets(output_dir: Path = Path("./data")):
    """
    Generate all evaluation datasets (1,500 test cases total)
    
    Args:
        output_dir: Directory to save all datasets
    """
    print("="*80)
    print("GENERATING ALL EVALUATION DATASETS")
    print("="*80)
    print()
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    total_cases = 0
    all_counts = {}
    
    # Generate each category
    print("📋 Category 1/6: Core Support Tasks")
    print("-" * 80)
    counts = generate_core_task_datasets(output_dir)
    all_counts["core_tasks"] = sum(counts.values())
    total_cases += all_counts["core_tasks"]
    print()
    
    print("🛡️  Category 2/6: Guardrail Validation")
    print("-" * 80)
    counts = generate_guardrail_datasets(output_dir)
    all_counts["guardrails"] = sum(counts.values())
    total_cases += all_counts["guardrails"]
    print()
    
    print("💬 Category 3/6: Multi-Turn Conversations")
    print("-" * 80)
    counts = generate_multi_turn_datasets(output_dir)
    all_counts["multi_turn"] = sum(counts.values())
    total_cases += all_counts["multi_turn"]
    print()
    
    print("🔀 Category 4/6: Edge Cases")
    print("-" * 80)
    counts = generate_edge_case_datasets(output_dir)
    all_counts["edge_cases"] = sum(counts.values())
    total_cases += all_counts["edge_cases"]
    print()
    
    print("🌍 Category 5/6: Multi-Language Support")
    print("-" * 80)
    counts = generate_multilang_datasets(output_dir)
    all_counts["multilang"] = sum(counts.values())
    total_cases += all_counts["multilang"]
    print()
    
    print("🏪 Category 6/6: Store Type Variations")
    print("-" * 80)
    counts = generate_store_type_datasets(output_dir)
    all_counts["store_types"] = sum(counts.values())
    total_cases += all_counts["store_types"]
    print()
    
    # Summary
    print("="*80)
    print("GENERATION COMPLETE")
    print("="*80)
    print()
    print("📊 Summary by Category:")
    print()
    print(f"  ✅ Core Support Tasks:        {all_counts['core_tasks']:4d} cases (40.0%)")
    print(f"  ✅ Multi-Turn Conversations:  {all_counts['multi_turn']:4d} cases (20.0%)")
    print(f"  ✅ Edge Cases:                {all_counts['edge_cases']:4d} cases (20.0%)")
    print(f"  ✅ Guardrail Validation:      {all_counts['guardrails']:4d} cases (10.0%)")
    print(f"  ✅ Multi-Language Support:    {all_counts['multilang']:4d} cases ( 6.7%)")
    print(f"  ✅ Store Type Variations:     {all_counts['store_types']:4d} cases ( 3.3%)")
    print("  " + "-" * 50)
    print(f"  📦 TOTAL:                     {total_cases:4d} cases (100.0%)")
    print()
    print(f"📁 All datasets saved to: {output_dir.absolute()}")
    print()
    print("✨ Ready to run evaluations!")
    print()
    print("Next steps:")
    print("  1. Run tests:          make test")
    print("  2. Generate reports:   make test-cov")
    print("  3. View coverage:      open reports/coverage/index.html")
    print()


if __name__ == "__main__":
    generate_all_datasets()

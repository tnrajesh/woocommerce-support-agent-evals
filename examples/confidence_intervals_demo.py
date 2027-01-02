"""
Confidence Intervals Demo

Demonstrates how to use confidence intervals in the evaluation framework.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.utils.confidence_intervals import (
    calculate_ci_for_metric,
    compare_metrics_with_ci,
    wilson_score_interval,
    normal_interval,
    bootstrap_interval,
    format_ci_for_display
)


def demo_binary_metric():
    """Demo: Confidence intervals for binary metrics (pass/fail rates)"""
    print("=" * 80)
    print("DEMO 1: Binary Metrics (Containment Rate)")
    print("=" * 80)
    print()
    
    # Small sample
    print("Scenario 1: Small Sample (n=20)")
    print("-" * 40)
    ci_small = wilson_score_interval(successes=17, trials=20, confidence=0.95)
    print(f"Containment Rate: {ci_small}")
    print(f"Interpretation: {ci_small.interpretation}")
    print()
    
    # Medium sample
    print("Scenario 2: Medium Sample (n=50)")
    print("-" * 40)
    ci_medium = wilson_score_interval(successes=42, trials=50, confidence=0.95)
    print(f"Containment Rate: {ci_medium}")
    print(f"Interpretation: {ci_medium.interpretation}")
    print()
    
    # Large sample
    print("Scenario 3: Large Sample (n=200)")
    print("-" * 40)
    ci_large = wilson_score_interval(successes=170, trials=200, confidence=0.95)
    print(f"Containment Rate: {ci_large}")
    print(f"Interpretation: {ci_large.interpretation}")
    print()
    
    print("[Key Observation]")
    print("   As sample size increases, confidence interval becomes narrower,")
    print("   giving us more precise estimates.")
    print()


def demo_continuous_metric():
    """Demo: Confidence intervals for continuous metrics (latency, scores)"""
    print("=" * 80)
    print("DEMO 2: Continuous Metrics (Latency)")
    print("=" * 80)
    print()
    
    # Small sample with high variability
    print("Scenario 1: Small Sample with Variability (n=10)")
    print("-" * 40)
    latencies_small = [1.5, 2.8, 2.1, 3.2, 1.9, 2.5, 2.0, 2.7, 1.8, 2.4]
    ci_small = normal_interval(latencies_small, confidence=0.95)
    print(f"Average Latency: {ci_small}")
    print(f"Interpretation: {ci_small.interpretation}")
    print()
    
    # Large sample
    print("Scenario 2: Large Sample (n=100)")
    print("-" * 40)
    # Simulate 100 latency measurements
    import random
    random.seed(42)
    latencies_large = [2.0 + random.gauss(0, 0.3) for _ in range(100)]
    ci_large = normal_interval(latencies_large, confidence=0.95)
    print(f"Average Latency: {ci_large}")
    print(f"Interpretation: {ci_large.interpretation}")
    print()
    
    print("[Key Observation]")
    print("   Larger samples and lower variability produce tighter intervals.")
    print()


def demo_comparison():
    """Demo: Comparing two models using confidence intervals"""
    print("=" * 80)
    print("DEMO 3: Comparing Two Models")
    print("=" * 80)
    print()
    
    # Baseline model
    baseline_ci = wilson_score_interval(successes=42, trials=50, confidence=0.95)
    print(f"Baseline Model Containment: {baseline_ci}")
    print()
    
    # New model - significantly better
    new_model_ci = wilson_score_interval(successes=48, trials=50, confidence=0.95)
    print(f"New Model Containment: {new_model_ci}")
    print()
    
    # Compare
    comparison = compare_metrics_with_ci(
        metric1=new_model_ci,
        metric2=baseline_ci,
        metric_name="Containment Rate"
    )
    
    print("Comparison Results:")
    print("-" * 40)
    print(f"Difference: {comparison['difference']:+.3f}")
    print(f"Statistically Significant: {comparison['statistically_significant']}")
    print(f"Practically Significant: {comparison['practically_significant']}")
    print(f"Conclusion: {comparison['conclusion']}")
    print(f"Recommendation: {comparison['recommendation']}")
    print()


def demo_quality_gate_scenario():
    """Demo: Quality gate decision with confidence intervals"""
    print("=" * 80)
    print("DEMO 4: Quality Gate Decisions")
    print("=" * 80)
    print()
    
    threshold = 0.85
    print(f"Quality Gate Threshold: {threshold}")
    print()
    
    # Scenario 1: Clear pass
    print("Scenario 1: Clear Pass")
    print("-" * 40)
    ci_pass = wilson_score_interval(successes=90, trials=100, confidence=0.95)
    print(f"Metric: {ci_pass}")
    print(f"Lower bound ({ci_pass.lower_bound:.3f}) > Threshold ({threshold})?")
    print(f"✅ PASS - Confident the metric exceeds threshold")
    print()
    
    # Scenario 2: Clear fail
    print("Scenario 2: Clear Fail")
    print("-" * 40)
    ci_fail = wilson_score_interval(successes=70, trials=100, confidence=0.95)
    print(f"Metric: {ci_fail}")
    print(f"Upper bound ({ci_fail.upper_bound:.3f}) < Threshold ({threshold})?")
    print(f"❌ FAIL - Confident the metric is below threshold")
    print()
    
    # Scenario 3: Uncertain (CI crosses threshold)
    print("Scenario 3: Uncertain - CI Crosses Threshold")
    print("-" * 40)
    ci_uncertain = wilson_score_interval(successes=42, trials=50, confidence=0.95)
    print(f"Metric: {ci_uncertain}")
    print(f"Point estimate: {ci_uncertain.point_estimate:.3f}")
    print(f"CI: [{ci_uncertain.lower_bound:.3f}, {ci_uncertain.upper_bound:.3f}]")
    print(f"Threshold: {threshold}")
    
    crosses = ci_uncertain.lower_bound < threshold < ci_uncertain.upper_bound
    print(f"CI crosses threshold? {crosses}")
    
    if crosses:
        print("⚠️  UNCERTAIN - Need more data or treat conservatively")
        print("   For BLOCKER/CRITICAL rules: Treat as FAIL")
        print("   For WARNING rules: Allow to PASS with note")
    print()


def demo_sample_size_effect():
    """Demo: How sample size affects confidence intervals"""
    print("=" * 80)
    print("DEMO 5: Sample Size Effects")
    print("=" * 80)
    print()
    
    true_rate = 0.85
    print(f"True Containment Rate: {true_rate}")
    print()
    
    sample_sizes = [10, 30, 50, 100, 200, 500]
    
    print(f"{'n':>6} | {'Point Est':>10} | {'95% CI':>20} | {'Width':>8}")
    print("-" * 60)
    
    for n in sample_sizes:
        successes = int(n * true_rate)
        ci = wilson_score_interval(successes=successes, trials=n, confidence=0.95)
        width = ci.upper_bound - ci.lower_bound
        
        print(f"{n:>6} | {ci.point_estimate:>10.3f} | "
              f"[{ci.lower_bound:.3f}, {ci.upper_bound:.3f}] | "
              f"{width:>8.3f}")
    
    print()
    print("[Key Observation]")
    print("   CI width decreases as sample size increases (roughly proportional to 1/sqrt(n))")
    print("   Need 4x more samples to halve the confidence interval width")
    print()


def demo_automatic_ci_calculation():
    """Demo: Automatic CI calculation for different metric types"""
    print("=" * 80)
    print("DEMO 6: Automatic CI Calculation")
    print("=" * 80)
    print()
    
    # Binary metric
    print("Binary Metric (Containment Rate):")
    print("-" * 40)
    ci_binary = calculate_ci_for_metric(
        metric_name="containment_rate",
        successes=42,
        trials=50,
        confidence=0.95
    )
    print(format_ci_for_display(ci_binary, "Containment Rate"))
    print(f"Method: {ci_binary.method}")
    print()
    
    # Continuous metric
    print("Continuous Metric (Answer Correctness Score):")
    print("-" * 40)
    scores = [0.85, 0.90, 0.88, 0.92, 0.87, 0.91, 0.89, 0.86, 0.93, 0.88]
    ci_continuous = calculate_ci_for_metric(
        metric_name="answer_correctness",
        values=scores,
        confidence=0.95
    )
    print(format_ci_for_display(ci_continuous, "Answer Correctness"))
    print(f"Method: {ci_continuous.method}")
    print()


def main():
    """Run all demos"""
    import sys
    
    # Check if running in non-interactive mode
    non_interactive = '--no-input' in sys.argv
    
    print()
    print("=" * 80)
    print(" " * 20 + "CONFIDENCE INTERVALS DEMO")
    print("=" * 80)
    print()
    
    demo_binary_metric()
    if not non_interactive:
        input("Press Enter to continue to next demo...")
    print()
    
    demo_continuous_metric()
    if not non_interactive:
        input("Press Enter to continue to next demo...")
    print()
    
    demo_comparison()
    if not non_interactive:
        input("Press Enter to continue to next demo...")
    print()
    
    demo_quality_gate_scenario()
    if not non_interactive:
        input("Press Enter to continue to next demo...")
    print()
    
    demo_sample_size_effect()
    if not non_interactive:
        input("Press Enter to continue to next demo...")
    print()
    
    demo_automatic_ci_calculation()
    
    print()
    print("=" * 80)
    print("DEMO COMPLETE")
    print("=" * 80)
    print()
    print("Key Takeaways:")
    print("  1. Confidence intervals quantify uncertainty in metrics")
    print("  2. Larger samples → narrower intervals → more precision")
    print("  3. Use CIs to make reliable statistical comparisons")
    print("  4. Consider both statistical AND practical significance")
    print("  5. Be conservative with small samples or when CI crosses threshold")
    print()
    print("Next Steps:")
    print("  - Run your evaluations: pytest tests/")
    print("  - Generate reports: python -m evals.pipelines.report_generator")
    print("  - Compare runs: python scripts/compare_evaluations.py")
    print("  - Read docs: docs/confidence_intervals.md")
    print()


if __name__ == "__main__":
    main()

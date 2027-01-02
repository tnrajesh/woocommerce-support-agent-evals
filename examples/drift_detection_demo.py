"""
Drift Detection Demo

Demonstrates drift detection capabilities with various scenarios.
"""

import numpy as np
from evals.utils.drift_detection import (
    calculate_metric_drift,
    detect_data_drift_categorical,
    detect_data_drift_continuous,
    analyze_evaluation_drift,
    get_drift_summary,
    DriftThresholds
)


def demo_metric_drift():
    """Demonstrate metric drift detection"""
    print("="*70)
    print("DEMO 1: Metric Drift Detection")
    print("="*70)
    
    scenarios = [
        ("Stable accuracy", 0.85, 0.85, True),
        ("Slight improvement", 0.85, 0.87, True),
        ("Minor degradation (warning)", 0.85, 0.80, True),
        ("Moderate degradation (critical)", 0.85, 0.74, True),
        ("Severe degradation (blocker)", 0.85, 0.60, True),
        ("Latency increase (degradation)", 1.5, 2.0, False),
        ("Latency decrease (improvement)", 2.0, 1.5, False),
    ]
    
    for desc, baseline, current, higher_is_better in scenarios:
        result = calculate_metric_drift(
            baseline_value=baseline,
            current_value=current,
            metric_name="test_metric",
            higher_is_better=higher_is_better
        )
        
        print(f"\n{desc}:")
        print(f"  Baseline: {baseline:.2f}, Current: {current:.2f}")
        print(f"  Change: {result.change_percent*100:+.1f}%")
        print(f"  Severity: {result.severity.value}")
        print(f"  Drift Detected: {result.drift_detected}")


def demo_categorical_drift():
    """Demonstrate categorical data drift"""
    print("\n" + "="*70)
    print("DEMO 2: Categorical Data Drift")
    print("="*70)
    
    scenarios = [
        (
            "Stable distribution",
            {'product': 100, 'order': 100, 'account': 100},
            {'product': 102, 'order': 98, 'account': 100}
        ),
        (
            "Moderate shift",
            {'product': 100, 'order': 100, 'account': 100},
            {'product': 150, 'order': 80, 'account': 70}
        ),
        (
            "Major shift",
            {'product': 200, 'order': 50, 'account': 50},
            {'product': 50, 'order': 200, 'account': 50}
        ),
    ]
    
    for desc, baseline, current in scenarios:
        result = detect_data_drift_categorical(
            baseline_distribution=baseline,
            current_distribution=current,
            metric_name="query_type"
        )
        
        print(f"\n{desc}:")
        print(f"  Baseline: {baseline}")
        print(f"  Current:  {current}")
        print(f"  Distance: {result.change_percent:.3f}")
        print(f"  P-value: {result.p_value:.4f}" if result.p_value else "  P-value: N/A")
        print(f"  Severity: {result.severity.value}")
        print(f"  Drift Detected: {result.drift_detected}")


def demo_continuous_drift():
    """Demonstrate continuous data drift"""
    print("\n" + "="*70)
    print("DEMO 3: Continuous Data Drift")
    print("="*70)
    
    np.random.seed(42)
    
    scenarios = [
        ("Stable distribution", 5.0, 5.0),
        ("Slight shift", 5.0, 5.3),
        ("Moderate shift", 5.0, 6.0),
        ("Large shift", 5.0, 8.0),
    ]
    
    for desc, baseline_mean, current_mean in scenarios:
        baseline_samples = list(np.random.normal(baseline_mean, 1.0, 100))
        current_samples = list(np.random.normal(current_mean, 1.0, 100))
        
        result = detect_data_drift_continuous(
            baseline_samples=baseline_samples,
            current_samples=current_samples,
            metric_name="query_length"
        )
        
        print(f"\n{desc}:")
        print(f"  Baseline mean: {baseline_mean:.2f}")
        print(f"  Current mean:  {current_mean:.2f}")
        print(f"  KS statistic: {result.test_statistic:.4f}" if result.test_statistic else "  KS: N/A")
        print(f"  P-value: {result.p_value:.4f}" if result.p_value else "  P-value: N/A")
        print(f"  Severity: {result.severity.value}")
        print(f"  Drift Detected: {result.drift_detected}")


def demo_evaluation_drift():
    """Demonstrate full evaluation drift analysis"""
    print("\n" + "="*70)
    print("DEMO 4: Full Evaluation Drift Analysis")
    print("="*70)
    
    baseline = {
        'overall_metrics': {
            'accuracy': 0.85,
            'precision': 0.82,
            'recall': 0.80,
            'f1_score': 0.81,
            'latency_p95': 1.5
        },
        'by_failure_mode': {
            'product_info': {
                'accuracy': 0.90,
                'latency_p95': 1.2
            },
            'order_status': {
                'accuracy': 0.80,
                'latency_p95': 1.8
            }
        }
    }
    
    # Scenario 1: Stable
    print("\n--- Scenario 1: Stable Performance ---")
    current_stable = baseline.copy()
    results = analyze_evaluation_drift(baseline, current_stable)
    summary = get_drift_summary(results)
    
    print(f"Metrics checked: {summary['total_metrics_checked']}")
    print(f"Metrics with drift: {summary['metrics_with_drift']}")
    print(f"Recommendation: {summary['recommendation']}")
    
    # Scenario 2: Minor degradation
    print("\n--- Scenario 2: Minor Degradation ---")
    current_minor = {
        'overall_metrics': {
            'accuracy': 0.80,  # 5.9% degradation
            'precision': 0.82,
            'recall': 0.80,
            'f1_score': 0.81,
            'latency_p95': 1.5
        },
        'by_failure_mode': baseline['by_failure_mode']
    }
    results = analyze_evaluation_drift(baseline, current_minor)
    summary = get_drift_summary(results)
    
    print(f"Metrics checked: {summary['total_metrics_checked']}")
    print(f"Metrics with drift: {summary['metrics_with_drift']}")
    print(f"Severity counts: {summary['severity_counts']}")
    print(f"Recommendation: {summary['recommendation']}")
    
    # Scenario 3: Severe degradation
    print("\n--- Scenario 3: Severe Degradation ---")
    current_severe = {
        'overall_metrics': {
            'accuracy': 0.60,  # 29.4% degradation
            'precision': 0.62,  # 24.4% degradation
            'recall': 0.80,
            'f1_score': 0.81,
            'latency_p95': 3.0  # 100% increase (degradation)
        },
        'by_failure_mode': {
            'product_info': {
                'accuracy': 0.65,  # 27.8% degradation
                'latency_p95': 1.2
            },
            'order_status': {
                'accuracy': 0.55,  # 31.3% degradation
                'latency_p95': 4.0  # 122% increase
            }
        }
    }
    results = analyze_evaluation_drift(baseline, current_severe)
    summary = get_drift_summary(results)
    
    print(f"Metrics checked: {summary['total_metrics_checked']}")
    print(f"Metrics with drift: {summary['metrics_with_drift']}")
    print(f"Severity counts: {summary['severity_counts']}")
    print(f"Has blocker: {summary['has_blocker_drift']}")
    print(f"Has critical: {summary['has_critical_drift']}")
    print(f"Recommendation: {summary['recommendation']}")
    
    # Show some drifted metrics
    blocker_results = [r for r in results if r.severity.value == 'blocker']
    if blocker_results:
        print(f"\nBLOCKER metrics:")
        for r in blocker_results[:3]:  # Show first 3
            print(f"  - {r.metric_name}: {r.baseline_value:.3f} → {r.current_value:.3f} ({r.change_percent*100:+.1f}%)")


def demo_custom_thresholds():
    """Demonstrate custom threshold configuration"""
    print("\n" + "="*70)
    print("DEMO 5: Custom Thresholds")
    print("="*70)
    
    # Strict thresholds for critical metrics
    strict = DriftThresholds(
        warning_threshold=0.02,   # 2%
        critical_threshold=0.05,  # 5%
        blocker_threshold=0.10    # 10%
    )
    
    # Relaxed thresholds for experimental metrics
    relaxed = DriftThresholds(
        warning_threshold=0.10,   # 10%
        critical_threshold=0.20,  # 20%
        blocker_threshold=0.40    # 40%
    )
    
    baseline_value = 0.85
    current_value = 0.78  # 8.2% degradation
    
    print(f"\nMetric: accuracy")
    print(f"Baseline: {baseline_value:.2f}, Current: {current_value:.2f}")
    print(f"Change: {(current_value - baseline_value)/baseline_value*100:+.1f}%")
    
    result_strict = calculate_metric_drift(baseline_value, current_value, "accuracy", strict)
    print(f"\nWith STRICT thresholds (2%/5%/10%):")
    print(f"  Severity: {result_strict.severity.value}")
    print(f"  Drift detected: {result_strict.drift_detected}")
    
    result_relaxed = calculate_metric_drift(baseline_value, current_value, "accuracy", relaxed)
    print(f"\nWith RELAXED thresholds (10%/20%/40%):")
    print(f"  Severity: {result_relaxed.severity.value}")
    print(f"  Drift detected: {result_relaxed.drift_detected}")


if __name__ == '__main__':
    print("\n" + "🔍 " + "DRIFT DETECTION DEMONSTRATION".center(68) + " 🔍")
    
    demo_metric_drift()
    demo_categorical_drift()
    demo_continuous_drift()
    demo_evaluation_drift()
    demo_custom_thresholds()
    
    print("\n" + "="*70)
    print("Demo complete! Check scripts/check_drift.py for production usage.")
    print("="*70 + "\n")

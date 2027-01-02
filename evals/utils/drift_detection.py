"""
Drift Detection Module for Production Monitoring

Detects three types of drift:
1. Metric Drift - Performance degradation
2. Data Drift - Distribution changes in inputs
3. Model/Agent Drift - Behavioral changes

Supports multiple statistical tests and configurable thresholds.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from scipy import stats
from collections import Counter
import json


class DriftSeverity(Enum):
    """Drift severity levels matching quality gates"""
    NONE = "none"
    WARNING = "warning"
    CRITICAL = "critical"
    BLOCKER = "blocker"


class DriftType(Enum):
    """Types of drift that can be detected"""
    METRIC = "metric"
    DATA = "data"
    MODEL = "model"


@dataclass
class DriftResult:
    """Result of drift detection analysis"""
    drift_detected: bool
    drift_type: DriftType
    severity: DriftSeverity
    metric_name: str
    baseline_value: float
    current_value: float
    change_percent: float
    statistical_test: str
    p_value: Optional[float] = None
    test_statistic: Optional[float] = None
    threshold_used: Optional[float] = None
    confidence_interval: Optional[Dict[str, float]] = None
    message: str = ""


@dataclass
class DriftThresholds:
    """Configurable thresholds for drift detection"""
    # Metric drift thresholds (percentage change)
    warning_threshold: float = 0.05  # 5% degradation
    critical_threshold: float = 0.10  # 10% degradation
    blocker_threshold: float = 0.20  # 20% degradation
    
    # Statistical significance
    p_value_threshold: float = 0.05  # 95% confidence
    
    # Data drift thresholds (distribution distance)
    distribution_warning: float = 0.1
    distribution_critical: float = 0.2
    distribution_blocker: float = 0.3


def calculate_metric_drift(
    baseline_value: float,
    current_value: float,
    metric_name: str,
    thresholds: Optional[DriftThresholds] = None,
    higher_is_better: bool = True
) -> DriftResult:
    """
    Detect drift in a single metric value.
    
    Args:
        baseline_value: Historical baseline metric value
        current_value: Current metric value
        metric_name: Name of the metric being checked
        thresholds: Custom thresholds (uses defaults if None)
        higher_is_better: Whether higher values are better (True for accuracy, False for latency)
    
    Returns:
        DriftResult with detection outcome
    """
    if thresholds is None:
        thresholds = DriftThresholds()
    
    # Calculate change
    if baseline_value == 0:
        change_percent = float('inf') if current_value != 0 else 0.0
    else:
        change_percent = (current_value - baseline_value) / baseline_value
    
    # Determine if this is degradation or improvement
    if higher_is_better:
        degradation = -change_percent  # Negative change is bad
    else:
        degradation = change_percent  # Positive change is bad
    
    # Determine severity
    if degradation <= 0:
        severity = DriftSeverity.NONE
        drift_detected = False
        message = f"{metric_name} improved or stable"
    elif degradation >= thresholds.blocker_threshold:
        severity = DriftSeverity.BLOCKER
        drift_detected = True
        message = f"{metric_name} degraded by {abs(change_percent)*100:.1f}% - BLOCKER"
    elif degradation >= thresholds.critical_threshold:
        severity = DriftSeverity.CRITICAL
        drift_detected = True
        message = f"{metric_name} degraded by {abs(change_percent)*100:.1f}% - CRITICAL"
    elif degradation >= thresholds.warning_threshold:
        severity = DriftSeverity.WARNING
        drift_detected = True
        message = f"{metric_name} degraded by {abs(change_percent)*100:.1f}% - WARNING"
    else:
        severity = DriftSeverity.NONE
        drift_detected = False
        message = f"{metric_name} within acceptable range"
    
    return DriftResult(
        drift_detected=drift_detected,
        drift_type=DriftType.METRIC,
        severity=severity,
        metric_name=metric_name,
        baseline_value=baseline_value,
        current_value=current_value,
        change_percent=change_percent,
        statistical_test="threshold_comparison",
        threshold_used=thresholds.blocker_threshold if severity == DriftSeverity.BLOCKER 
                      else thresholds.critical_threshold if severity == DriftSeverity.CRITICAL
                      else thresholds.warning_threshold,
        message=message
    )


def chi_square_test(
    baseline_distribution: Dict[str, int],
    current_distribution: Dict[str, int],
    p_threshold: float = 0.05
) -> Tuple[float, float, bool]:
    """
    Perform chi-square test for categorical distribution drift.
    
    Args:
        baseline_distribution: Historical category counts
        current_distribution: Current category counts
        p_threshold: P-value threshold for significance
    
    Returns:
        Tuple of (chi2_statistic, p_value, is_significant)
    """
    # Align categories
    all_categories = set(baseline_distribution.keys()) | set(current_distribution.keys())
    
    observed = np.array([current_distribution.get(cat, 0) for cat in all_categories])
    expected = np.array([baseline_distribution.get(cat, 0) for cat in all_categories])
    
    # Normalize to same total
    if expected.sum() > 0:
        expected = expected * (observed.sum() / expected.sum())
    
    # Avoid division by zero
    mask = expected > 0
    if not mask.any():
        return 0.0, 1.0, False
    
    chi2_stat, p_value = stats.chisquare(observed[mask], expected[mask])
    
    return float(chi2_stat), float(p_value), p_value < p_threshold


def kolmogorov_smirnov_test(
    baseline_samples: List[float],
    current_samples: List[float],
    p_threshold: float = 0.05
) -> Tuple[float, float, bool]:
    """
    Perform Kolmogorov-Smirnov test for continuous distribution drift.
    
    Args:
        baseline_samples: Historical sample values
        current_samples: Current sample values
        p_threshold: P-value threshold for significance
    
    Returns:
        Tuple of (ks_statistic, p_value, is_significant)
    """
    if len(baseline_samples) < 2 or len(current_samples) < 2:
        return 0.0, 1.0, False
    
    ks_stat, p_value = stats.ks_2samp(baseline_samples, current_samples)
    
    return float(ks_stat), float(p_value), p_value < p_threshold


def calculate_distribution_distance(
    baseline_distribution: Dict[str, float],
    current_distribution: Dict[str, float]
) -> float:
    """
    Calculate Jensen-Shannon divergence between two distributions.
    
    Args:
        baseline_distribution: Historical probability distribution
        current_distribution: Current probability distribution
    
    Returns:
        JS divergence (0 = identical, 1 = completely different)
    """
    all_keys = set(baseline_distribution.keys()) | set(current_distribution.keys())
    
    p = np.array([baseline_distribution.get(k, 0) for k in all_keys])
    q = np.array([current_distribution.get(k, 0) for k in all_keys])
    
    # Normalize
    p = p / p.sum() if p.sum() > 0 else p
    q = q / q.sum() if q.sum() > 0 else q
    
    # Jensen-Shannon divergence
    m = (p + q) / 2
    
    def kl_div(a, b):
        mask = (a > 0) & (b > 0)
        if not mask.any():
            return 0.0
        return np.sum(a[mask] * np.log(a[mask] / b[mask]))
    
    js_div = (kl_div(p, m) + kl_div(q, m)) / 2
    
    return float(np.sqrt(js_div))  # JS distance (square root of divergence)


def detect_data_drift_categorical(
    baseline_distribution: Dict[str, int],
    current_distribution: Dict[str, int],
    metric_name: str,
    thresholds: Optional[DriftThresholds] = None
) -> DriftResult:
    """
    Detect drift in categorical data distribution.
    
    Args:
        baseline_distribution: Historical category counts
        current_distribution: Current category counts
        metric_name: Name of the distribution being checked
        thresholds: Custom thresholds (uses defaults if None)
    
    Returns:
        DriftResult with detection outcome
    """
    if thresholds is None:
        thresholds = DriftThresholds()
    
    # Perform chi-square test
    chi2_stat, p_value, is_significant = chi_square_test(
        baseline_distribution, 
        current_distribution,
        thresholds.p_value_threshold
    )
    
    # Calculate distribution distance
    baseline_probs = {k: v/sum(baseline_distribution.values()) 
                     for k, v in baseline_distribution.items()}
    current_probs = {k: v/sum(current_distribution.values()) 
                    for k, v in current_distribution.items()}
    distance = calculate_distribution_distance(baseline_probs, current_probs)
    
    # Determine severity based on distance
    if distance >= thresholds.distribution_blocker:
        severity = DriftSeverity.BLOCKER
        drift_detected = True
        message = f"Severe distribution shift in {metric_name} (distance={distance:.3f})"
    elif distance >= thresholds.distribution_critical:
        severity = DriftSeverity.CRITICAL
        drift_detected = True
        message = f"Critical distribution shift in {metric_name} (distance={distance:.3f})"
    elif distance >= thresholds.distribution_warning:
        severity = DriftSeverity.WARNING
        drift_detected = True
        message = f"Warning: distribution shift in {metric_name} (distance={distance:.3f})"
    else:
        severity = DriftSeverity.NONE
        drift_detected = False
        message = f"No significant drift in {metric_name}"
    
    return DriftResult(
        drift_detected=drift_detected,
        drift_type=DriftType.DATA,
        severity=severity,
        metric_name=metric_name,
        baseline_value=len(baseline_distribution),
        current_value=len(current_distribution),
        change_percent=distance,
        statistical_test="chi_square",
        p_value=p_value,
        test_statistic=chi2_stat,
        threshold_used=thresholds.distribution_blocker if severity == DriftSeverity.BLOCKER
                      else thresholds.distribution_critical if severity == DriftSeverity.CRITICAL
                      else thresholds.distribution_warning,
        message=message
    )


def detect_data_drift_continuous(
    baseline_samples: List[float],
    current_samples: List[float],
    metric_name: str,
    thresholds: Optional[DriftThresholds] = None
) -> DriftResult:
    """
    Detect drift in continuous data distribution.
    
    Args:
        baseline_samples: Historical sample values
        current_samples: Current sample values
        metric_name: Name of the distribution being checked
        thresholds: Custom thresholds (uses defaults if None)
    
    Returns:
        DriftResult with detection outcome
    """
    if thresholds is None:
        thresholds = DriftThresholds()
    
    # Perform KS test
    ks_stat, p_value, is_significant = kolmogorov_smirnov_test(
        baseline_samples,
        current_samples,
        thresholds.p_value_threshold
    )
    
    # KS statistic is already a distance measure (0-1)
    distance = ks_stat
    
    # Determine severity
    if distance >= thresholds.distribution_blocker:
        severity = DriftSeverity.BLOCKER
        drift_detected = True
        message = f"Severe distribution shift in {metric_name} (KS={distance:.3f})"
    elif distance >= thresholds.distribution_critical:
        severity = DriftSeverity.CRITICAL
        drift_detected = True
        message = f"Critical distribution shift in {metric_name} (KS={distance:.3f})"
    elif distance >= thresholds.distribution_warning:
        severity = DriftSeverity.WARNING
        drift_detected = True
        message = f"Warning: distribution shift in {metric_name} (KS={distance:.3f})"
    else:
        severity = DriftSeverity.NONE
        drift_detected = False
        message = f"No significant drift in {metric_name}"
    
    baseline_mean = np.mean(baseline_samples)
    current_mean = np.mean(current_samples)
    
    return DriftResult(
        drift_detected=drift_detected,
        drift_type=DriftType.DATA,
        severity=severity,
        metric_name=metric_name,
        baseline_value=baseline_mean,
        current_value=current_mean,
        change_percent=distance,
        statistical_test="kolmogorov_smirnov",
        p_value=p_value,
        test_statistic=ks_stat,
        threshold_used=thresholds.distribution_blocker if severity == DriftSeverity.BLOCKER
                      else thresholds.distribution_critical if severity == DriftSeverity.CRITICAL
                      else thresholds.distribution_warning,
        message=message
    )


def analyze_evaluation_drift(
    baseline_results: Dict[str, Any],
    current_results: Dict[str, Any],
    thresholds: Optional[DriftThresholds] = None
) -> List[DriftResult]:
    """
    Analyze drift across all metrics in evaluation results.
    
    Args:
        baseline_results: Historical evaluation results
        current_results: Current evaluation results
        thresholds: Custom thresholds (uses defaults if None)
    
    Returns:
        List of DriftResult for each metric analyzed
    """
    if thresholds is None:
        thresholds = DriftThresholds()
    
    drift_results = []
    
    # Check overall metrics
    baseline_metrics = baseline_results.get('overall_metrics', {})
    current_metrics = current_results.get('overall_metrics', {})
    
    for metric_name, baseline_value in baseline_metrics.items():
        if metric_name in current_metrics:
            current_value = current_metrics[metric_name]
            
            # Determine if higher is better based on metric name
            higher_is_better = not any(x in metric_name.lower() 
                                      for x in ['latency', 'error', 'time', 'cost'])
            
            result = calculate_metric_drift(
                baseline_value=baseline_value,
                current_value=current_value,
                metric_name=metric_name,
                thresholds=thresholds,
                higher_is_better=higher_is_better
            )
            drift_results.append(result)
    
    # Check per-failure-mode metrics
    baseline_modes = baseline_results.get('by_failure_mode', {})
    current_modes = current_results.get('by_failure_mode', {})
    
    for mode_name, mode_data in baseline_modes.items():
        if mode_name in current_modes:
            for metric_name, baseline_value in mode_data.items():
                if metric_name in current_modes[mode_name]:
                    current_value = current_modes[mode_name][metric_name]
                    
                    higher_is_better = not any(x in metric_name.lower() 
                                              for x in ['latency', 'error', 'time', 'cost'])
                    
                    result = calculate_metric_drift(
                        baseline_value=baseline_value,
                        current_value=current_value,
                        metric_name=f"{mode_name}.{metric_name}",
                        thresholds=thresholds,
                        higher_is_better=higher_is_better
                    )
                    drift_results.append(result)
    
    return drift_results


def get_drift_summary(drift_results: List[DriftResult]) -> Dict[str, Any]:
    """
    Generate summary statistics from drift analysis.
    
    Args:
        drift_results: List of drift detection results
    
    Returns:
        Dictionary with summary statistics
    """
    total_metrics = len(drift_results)
    drifted_metrics = sum(1 for r in drift_results if r.drift_detected)
    
    severity_counts = {
        'blocker': sum(1 for r in drift_results if r.severity == DriftSeverity.BLOCKER),
        'critical': sum(1 for r in drift_results if r.severity == DriftSeverity.CRITICAL),
        'warning': sum(1 for r in drift_results if r.severity == DriftSeverity.WARNING),
        'none': sum(1 for r in drift_results if r.severity == DriftSeverity.NONE)
    }
    
    has_blocker = severity_counts['blocker'] > 0
    has_critical = severity_counts['critical'] > 0
    
    return {
        'total_metrics_checked': total_metrics,
        'metrics_with_drift': drifted_metrics,
        'drift_rate': drifted_metrics / total_metrics if total_metrics > 0 else 0.0,
        'severity_counts': severity_counts,
        'has_blocker_drift': has_blocker,
        'has_critical_drift': has_critical,
        'recommendation': 'DO_NOT_DEPLOY' if has_blocker else 
                         'INVESTIGATE' if has_critical else
                         'REVIEW' if drifted_metrics > 0 else
                         'PROCEED'
    }

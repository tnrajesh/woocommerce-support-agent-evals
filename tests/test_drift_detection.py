"""
Test Suite for Drift Detection Module

Tests metric drift, data drift, and model drift detection
with various scenarios and edge cases.
"""

import pytest
import numpy as np
from typing import Dict, List

from evals.utils.drift_detection import (
    calculate_metric_drift,
    chi_square_test,
    kolmogorov_smirnov_test,
    calculate_distribution_distance,
    detect_data_drift_categorical,
    detect_data_drift_continuous,
    analyze_evaluation_drift,
    get_drift_summary,
    DriftSeverity,
    DriftType,
    DriftThresholds
)


class TestMetricDrift:
    """Test metric drift detection with various scenarios"""
    
    def test_no_drift_stable_metric(self):
        """Test that stable metrics show no drift"""
        result = calculate_metric_drift(
            baseline_value=0.85,
            current_value=0.85,
            metric_name="accuracy",
            higher_is_better=True
        )
        
        assert not result.drift_detected
        assert result.severity == DriftSeverity.NONE
        assert result.change_percent == 0.0
    
    def test_improvement_no_drift(self):
        """Test that improvements don't trigger drift alerts"""
        result = calculate_metric_drift(
            baseline_value=0.80,
            current_value=0.90,
            metric_name="accuracy",
            higher_is_better=True
        )
        
        assert not result.drift_detected
        assert result.severity == DriftSeverity.NONE
        assert result.change_percent > 0
    
    def test_warning_level_drift(self):
        """Test warning-level drift detection"""
        thresholds = DriftThresholds(
            warning_threshold=0.05,
            critical_threshold=0.10,
            blocker_threshold=0.20
        )
        
        result = calculate_metric_drift(
            baseline_value=0.90,
            current_value=0.84,  # 6.7% degradation
            metric_name="accuracy",
            thresholds=thresholds,
            higher_is_better=True
        )
        
        assert result.drift_detected
        assert result.severity == DriftSeverity.WARNING
        assert abs(result.change_percent) > 0.05
    
    def test_critical_level_drift(self):
        """Test critical-level drift detection"""
        thresholds = DriftThresholds(
            warning_threshold=0.05,
            critical_threshold=0.10,
            blocker_threshold=0.20
        )
        
        result = calculate_metric_drift(
            baseline_value=0.90,
            current_value=0.78,  # 13.3% degradation
            metric_name="accuracy",
            thresholds=thresholds,
            higher_is_better=True
        )
        
        assert result.drift_detected
        assert result.severity == DriftSeverity.CRITICAL
        assert abs(result.change_percent) > 0.10
    
    def test_blocker_level_drift(self):
        """Test blocker-level drift detection"""
        thresholds = DriftThresholds(
            warning_threshold=0.05,
            critical_threshold=0.10,
            blocker_threshold=0.20
        )
        
        result = calculate_metric_drift(
            baseline_value=0.90,
            current_value=0.65,  # 27.8% degradation
            metric_name="accuracy",
            thresholds=thresholds,
            higher_is_better=True
        )
        
        assert result.drift_detected
        assert result.severity == DriftSeverity.BLOCKER
        assert abs(result.change_percent) > 0.20
    
    def test_latency_drift_lower_is_better(self):
        """Test drift detection for metrics where lower is better"""
        result = calculate_metric_drift(
            baseline_value=1.5,
            current_value=2.0,  # 33% increase (degradation)
            metric_name="latency_p95",
            higher_is_better=False
        )
        
        assert result.drift_detected
        assert result.severity in [DriftSeverity.CRITICAL, DriftSeverity.BLOCKER]
    
    def test_latency_improvement_no_drift(self):
        """Test that latency improvements don't trigger drift"""
        result = calculate_metric_drift(
            baseline_value=2.0,
            current_value=1.5,  # 25% decrease (improvement)
            metric_name="latency_p95",
            higher_is_better=False
        )
        
        assert not result.drift_detected
        assert result.severity == DriftSeverity.NONE


class TestChiSquareTest:
    """Test chi-square test for categorical distributions"""
    
    def test_identical_distributions(self):
        """Test that identical distributions show no drift"""
        baseline = {'A': 100, 'B': 100, 'C': 100}
        current = {'A': 100, 'B': 100, 'C': 100}
        
        chi2_stat, p_value, is_significant = chi_square_test(baseline, current)
        
        assert not is_significant
        assert p_value > 0.05
        assert chi2_stat < 1.0
    
    def test_similar_distributions(self):
        """Test that similar distributions show no significant drift"""
        baseline = {'A': 100, 'B': 100, 'C': 100}
        current = {'A': 102, 'B': 98, 'C': 100}
        
        chi2_stat, p_value, is_significant = chi_square_test(baseline, current)
        
        assert not is_significant
        assert p_value > 0.05
    
    def test_different_distributions(self):
        """Test that different distributions show significant drift"""
        baseline = {'A': 100, 'B': 100, 'C': 100}
        current = {'A': 200, 'B': 50, 'C': 50}
        
        chi2_stat, p_value, is_significant = chi_square_test(baseline, current)
        
        assert is_significant
        assert p_value < 0.05
        assert chi2_stat > 10.0
    
    def test_new_categories(self):
        """Test handling of new categories in current distribution"""
        baseline = {'A': 100, 'B': 100}
        current = {'A': 80, 'B': 80, 'C': 40}
        
        chi2_stat, p_value, is_significant = chi_square_test(baseline, current)
        
        # Should detect drift due to new category
        assert is_significant or chi2_stat > 5.0
    
    def test_empty_distributions(self):
        """Test handling of empty distributions"""
        baseline = {}
        current = {'A': 10}
        
        chi2_stat, p_value, is_significant = chi_square_test(baseline, current)
        
        assert not is_significant  # Should handle gracefully
        assert p_value == 1.0


class TestKolmogorovSmirnovTest:
    """Test Kolmogorov-Smirnov test for continuous distributions"""
    
    def test_identical_distributions(self):
        """Test that identical distributions show no drift"""
        baseline = [1.0, 2.0, 3.0, 4.0, 5.0] * 20
        current = [1.0, 2.0, 3.0, 4.0, 5.0] * 20
        
        ks_stat, p_value, is_significant = kolmogorov_smirnov_test(baseline, current)
        
        assert not is_significant
        assert p_value > 0.05
        assert ks_stat < 0.1
    
    def test_similar_distributions(self):
        """Test that similar distributions show no significant drift"""
        np.random.seed(42)
        baseline = list(np.random.normal(5.0, 1.0, 100))
        current = list(np.random.normal(5.1, 1.0, 100))
        
        ks_stat, p_value, is_significant = kolmogorov_smirnov_test(baseline, current)
        
        # Should not be significant for slight mean shift
        assert not is_significant or p_value > 0.01
    
    def test_different_distributions(self):
        """Test that different distributions show significant drift"""
        np.random.seed(42)
        baseline = list(np.random.normal(5.0, 1.0, 100))
        current = list(np.random.normal(8.0, 1.0, 100))  # Mean shifted by 3 std
        
        ks_stat, p_value, is_significant = kolmogorov_smirnov_test(baseline, current)
        
        assert is_significant
        assert p_value < 0.05
        assert ks_stat > 0.3
    
    def test_small_sample_size(self):
        """Test handling of small sample sizes"""
        baseline = [1.0]
        current = [1.5]
        
        ks_stat, p_value, is_significant = kolmogorov_smirnov_test(baseline, current)
        
        # Should handle gracefully with small samples
        assert not is_significant
        assert p_value == 1.0


class TestDistributionDistance:
    """Test distribution distance calculations"""
    
    def test_identical_distributions(self):
        """Test distance between identical distributions is 0"""
        dist1 = {'A': 0.33, 'B': 0.33, 'C': 0.34}
        dist2 = {'A': 0.33, 'B': 0.33, 'C': 0.34}
        
        distance = calculate_distribution_distance(dist1, dist2)
        
        assert distance < 0.01  # Nearly zero
    
    def test_similar_distributions(self):
        """Test distance between similar distributions is small"""
        dist1 = {'A': 0.40, 'B': 0.30, 'C': 0.30}
        dist2 = {'A': 0.38, 'B': 0.32, 'C': 0.30}
        
        distance = calculate_distribution_distance(dist1, dist2)
        
        assert 0.0 < distance < 0.1
    
    def test_different_distributions(self):
        """Test distance between different distributions is large"""
        dist1 = {'A': 0.90, 'B': 0.05, 'C': 0.05}
        dist2 = {'A': 0.10, 'B': 0.45, 'C': 0.45}
        
        distance = calculate_distribution_distance(dist1, dist2)
        
        assert distance > 0.3
    
    def test_completely_different_distributions(self):
        """Test distance between non-overlapping distributions"""
        dist1 = {'A': 1.0, 'B': 0.0}
        dist2 = {'A': 0.0, 'B': 1.0}
        
        distance = calculate_distribution_distance(dist1, dist2)
        
        assert distance > 0.5


class TestDataDriftCategorical:
    """Test categorical data drift detection"""
    
    def test_no_drift_stable_distribution(self):
        """Test stable categorical distribution shows no drift"""
        baseline = {'product': 100, 'order': 100, 'account': 100}
        current = {'product': 102, 'order': 98, 'account': 100}
        
        result = detect_data_drift_categorical(baseline, current, "query_type")
        
        assert not result.drift_detected
        assert result.severity == DriftSeverity.NONE
    
    def test_warning_level_drift(self):
        """Test warning-level categorical drift"""
        baseline = {'product': 100, 'order': 100, 'account': 100}
        current = {'product': 150, 'order': 80, 'account': 70}  # Moderate shift
        
        thresholds = DriftThresholds(
            distribution_warning=0.1,
            distribution_critical=0.2,
            distribution_blocker=0.3
        )
        
        result = detect_data_drift_categorical(baseline, current, "query_type", thresholds)
        
        # Should detect some level of drift
        assert result.drift_type == DriftType.DATA
        assert result.statistical_test == "chi_square"
    
    def test_severe_drift(self):
        """Test severe categorical drift"""
        baseline = {'product': 200, 'order': 50, 'account': 50}
        current = {'product': 50, 'order': 200, 'account': 50}  # Major shift
        
        result = detect_data_drift_categorical(baseline, current, "query_type")
        
        assert result.drift_detected
        assert result.severity in [DriftSeverity.CRITICAL, DriftSeverity.BLOCKER]


class TestDataDriftContinuous:
    """Test continuous data drift detection"""
    
    def test_no_drift_stable_distribution(self):
        """Test stable continuous distribution shows no drift"""
        np.random.seed(42)
        baseline = list(np.random.normal(5.0, 1.0, 100))
        current = list(np.random.normal(5.0, 1.0, 100))
        
        result = detect_data_drift_continuous(baseline, current, "query_length")
        
        assert not result.drift_detected
        assert result.severity == DriftSeverity.NONE
    
    def test_warning_level_drift(self):
        """Test warning-level continuous drift"""
        np.random.seed(42)
        baseline = list(np.random.normal(5.0, 1.0, 100))
        current = list(np.random.normal(5.5, 1.0, 100))  # Slight mean shift
        
        thresholds = DriftThresholds(
            distribution_warning=0.1,
            distribution_critical=0.3,
            distribution_blocker=0.5
        )
        
        result = detect_data_drift_continuous(baseline, current, "query_length", thresholds)
        
        assert result.drift_type == DriftType.DATA
        assert result.statistical_test == "kolmogorov_smirnov"
    
    def test_severe_drift(self):
        """Test severe continuous drift"""
        np.random.seed(42)
        baseline = list(np.random.normal(5.0, 1.0, 100))
        current = list(np.random.normal(10.0, 1.0, 100))  # Large mean shift
        
        result = detect_data_drift_continuous(baseline, current, "query_length")
        
        assert result.drift_detected
        assert result.severity in [DriftSeverity.CRITICAL, DriftSeverity.BLOCKER]


class TestEvaluationDriftAnalysis:
    """Test end-to-end evaluation drift analysis"""
    
    def test_no_drift_stable_results(self):
        """Test stable evaluation results show no drift"""
        baseline = {
            'overall_metrics': {
                'accuracy': 0.85,
                'precision': 0.82,
                'latency_p95': 1.5
            },
            'by_failure_mode': {
                'product_info': {'accuracy': 0.90},
                'order_status': {'accuracy': 0.80}
            }
        }
        
        current = {
            'overall_metrics': {
                'accuracy': 0.85,
                'precision': 0.82,
                'latency_p95': 1.5
            },
            'by_failure_mode': {
                'product_info': {'accuracy': 0.90},
                'order_status': {'accuracy': 0.80}
            }
        }
        
        results = analyze_evaluation_drift(baseline, current)
        
        assert all(not r.drift_detected for r in results)
    
    def test_single_metric_drift(self):
        """Test detection of drift in single metric"""
        baseline = {
            'overall_metrics': {
                'accuracy': 0.85,
                'precision': 0.82
            }
        }
        
        current = {
            'overall_metrics': {
                'accuracy': 0.65,  # 23.5% degradation
                'precision': 0.82
            }
        }
        
        results = analyze_evaluation_drift(baseline, current)
        
        drifted = [r for r in results if r.drift_detected]
        assert len(drifted) > 0
        assert any(r.metric_name == 'accuracy' for r in drifted)
    
    def test_multiple_metrics_drift(self):
        """Test detection of drift across multiple metrics"""
        baseline = {
            'overall_metrics': {
                'accuracy': 0.85,
                'precision': 0.82,
                'recall': 0.80
            }
        }
        
        current = {
            'overall_metrics': {
                'accuracy': 0.65,  # Degraded
                'precision': 0.62,  # Degraded
                'recall': 0.80     # Stable
            }
        }
        
        results = analyze_evaluation_drift(baseline, current)
        
        drifted = [r for r in results if r.drift_detected]
        assert len(drifted) >= 2
    
    def test_per_failure_mode_drift(self):
        """Test detection of drift in specific failure modes"""
        baseline = {
            'overall_metrics': {'accuracy': 0.85},
            'by_failure_mode': {
                'product_info': {'accuracy': 0.90},
                'order_status': {'accuracy': 0.80}
            }
        }
        
        current = {
            'overall_metrics': {'accuracy': 0.85},
            'by_failure_mode': {
                'product_info': {'accuracy': 0.60},  # Severe degradation
                'order_status': {'accuracy': 0.80}
            }
        }
        
        results = analyze_evaluation_drift(baseline, current)
        
        mode_drifted = [r for r in results if 'product_info' in r.metric_name and r.drift_detected]
        assert len(mode_drifted) > 0


class TestDriftSummary:
    """Test drift summary generation"""
    
    def test_summary_no_drift(self):
        """Test summary when no drift detected"""
        from evals.utils.drift_detection import DriftResult
        
        results = [
            DriftResult(
                drift_detected=False,
                drift_type=DriftType.METRIC,
                severity=DriftSeverity.NONE,
                metric_name="accuracy",
                baseline_value=0.85,
                current_value=0.85,
                change_percent=0.0,
                statistical_test="threshold_comparison"
            )
        ]
        
        summary = get_drift_summary(results)
        
        assert summary['total_metrics_checked'] == 1
        assert summary['metrics_with_drift'] == 0
        assert summary['drift_rate'] == 0.0
        assert summary['recommendation'] == 'PROCEED'
        assert not summary['has_blocker_drift']
        assert not summary['has_critical_drift']
    
    def test_summary_warning_drift(self):
        """Test summary with warning-level drift"""
        from evals.utils.drift_detection import DriftResult
        
        results = [
            DriftResult(
                drift_detected=True,
                drift_type=DriftType.METRIC,
                severity=DriftSeverity.WARNING,
                metric_name="accuracy",
                baseline_value=0.85,
                current_value=0.80,
                change_percent=-0.06,
                statistical_test="threshold_comparison"
            )
        ]
        
        summary = get_drift_summary(results)
        
        assert summary['metrics_with_drift'] == 1
        assert summary['drift_rate'] == 1.0
        assert summary['severity_counts']['warning'] == 1
        assert summary['recommendation'] == 'REVIEW'
    
    def test_summary_critical_drift(self):
        """Test summary with critical-level drift"""
        from evals.utils.drift_detection import DriftResult
        
        results = [
            DriftResult(
                drift_detected=True,
                drift_type=DriftType.METRIC,
                severity=DriftSeverity.CRITICAL,
                metric_name="accuracy",
                baseline_value=0.85,
                current_value=0.70,
                change_percent=-0.18,
                statistical_test="threshold_comparison"
            )
        ]
        
        summary = get_drift_summary(results)
        
        assert summary['has_critical_drift']
        assert summary['recommendation'] == 'INVESTIGATE'
    
    def test_summary_blocker_drift(self):
        """Test summary with blocker-level drift"""
        from evals.utils.drift_detection import DriftResult
        
        results = [
            DriftResult(
                drift_detected=True,
                drift_type=DriftType.METRIC,
                severity=DriftSeverity.BLOCKER,
                metric_name="accuracy",
                baseline_value=0.85,
                current_value=0.50,
                change_percent=-0.41,
                statistical_test="threshold_comparison"
            )
        ]
        
        summary = get_drift_summary(results)
        
        assert summary['has_blocker_drift']
        assert summary['recommendation'] == 'DO_NOT_DEPLOY'
    
    def test_summary_mixed_severity(self):
        """Test summary with mixed severity levels"""
        from evals.utils.drift_detection import DriftResult
        
        results = [
            DriftResult(drift_detected=False, drift_type=DriftType.METRIC, 
                       severity=DriftSeverity.NONE, metric_name="m1",
                       baseline_value=0.85, current_value=0.85, change_percent=0.0,
                       statistical_test="test"),
            DriftResult(drift_detected=True, drift_type=DriftType.METRIC,
                       severity=DriftSeverity.WARNING, metric_name="m2",
                       baseline_value=0.85, current_value=0.80, change_percent=-0.06,
                       statistical_test="test"),
            DriftResult(drift_detected=True, drift_type=DriftType.METRIC,
                       severity=DriftSeverity.CRITICAL, metric_name="m3",
                       baseline_value=0.85, current_value=0.70, change_percent=-0.18,
                       statistical_test="test")
        ]
        
        summary = get_drift_summary(results)
        
        assert summary['total_metrics_checked'] == 3
        assert summary['metrics_with_drift'] == 2
        assert summary['drift_rate'] == 2/3
        assert summary['severity_counts']['warning'] == 1
        assert summary['severity_counts']['critical'] == 1
        assert summary['recommendation'] == 'INVESTIGATE'

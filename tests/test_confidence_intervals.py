"""
Tests for confidence interval functionality
"""

import pytest
from evals.utils.confidence_intervals import (
    wilson_score_interval,
    normal_interval,
    bootstrap_interval,
    calculate_ci_for_metric,
    compare_metrics_with_ci,
    CIMethod
)


class TestWilsonScoreInterval:
    """Test Wilson score interval for binomial proportions"""
    
    def test_perfect_score(self):
        """Test with 100% success rate"""
        ci = wilson_score_interval(successes=50, trials=50, confidence=0.95)
        
        assert ci.point_estimate == 1.0
        assert ci.lower_bound < 1.0  # Should have some uncertainty
        assert ci.upper_bound == 1.0
        assert ci.sample_size == 50
    
    def test_zero_score(self):
        """Test with 0% success rate"""
        ci = wilson_score_interval(successes=0, trials=50, confidence=0.95)
        
        assert ci.point_estimate == 0.0
        assert ci.lower_bound == 0.0
        assert ci.upper_bound > 0.0  # Should have some uncertainty
    
    def test_typical_score(self):
        """Test with typical success rate"""
        ci = wilson_score_interval(successes=42, trials=50, confidence=0.95)
        
        assert 0.8 < ci.point_estimate < 0.9
        assert ci.lower_bound < ci.point_estimate
        assert ci.upper_bound > ci.point_estimate
        assert ci.margin_of_error > 0
    
    def test_sample_size_effect(self):
        """Test that larger samples produce narrower intervals"""
        ci_small = wilson_score_interval(successes=8, trials=10, confidence=0.95)
        ci_large = wilson_score_interval(successes=80, trials=100, confidence=0.95)
        
        width_small = ci_small.upper_bound - ci_small.lower_bound
        width_large = ci_large.upper_bound - ci_large.lower_bound
        
        assert width_small > width_large


class TestNormalInterval:
    """Test normal approximation confidence interval"""
    
    def test_single_value(self):
        """Test with single value"""
        ci = normal_interval(values=[5.0], confidence=0.95)
        
        assert ci.point_estimate == 5.0
        assert ci.lower_bound == 5.0
        assert ci.upper_bound == 5.0
        assert ci.margin_of_error == 0.0
    
    def test_typical_values(self):
        """Test with typical continuous values"""
        values = [2.1, 2.3, 1.8, 2.5, 2.0, 1.9, 2.2, 2.4, 1.7, 2.6]
        ci = normal_interval(values=values, confidence=0.95)
        
        mean = sum(values) / len(values)
        assert abs(ci.point_estimate - mean) < 0.01
        assert ci.lower_bound < mean
        assert ci.upper_bound > mean
    
    def test_no_variability(self):
        """Test with no variability in values"""
        values = [5.0] * 10
        ci = normal_interval(values=values, confidence=0.95)
        
        assert ci.point_estimate == 5.0
        # With no variability, CI should be very narrow (essentially a point)
        assert abs(ci.upper_bound - ci.lower_bound) < 0.01


class TestBootstrapInterval:
    """Test bootstrap confidence interval"""
    
    def test_typical_values(self):
        """Test with typical values"""
        values = [1.5, 2.0, 2.5, 3.0, 3.5, 2.2, 1.8, 2.7, 2.3, 1.9]
        ci = bootstrap_interval(values=values, confidence=0.95, n_iterations=1000)
        
        mean = sum(values) / len(values)
        assert abs(ci.point_estimate - mean) < 0.01
        assert ci.lower_bound < mean
        assert ci.upper_bound > mean
    
    def test_single_value(self):
        """Test with single value"""
        ci = bootstrap_interval(values=[5.0], confidence=0.95)
        
        assert ci.point_estimate == 5.0
        assert ci.lower_bound == 5.0
        assert ci.upper_bound == 5.0


class TestCalculateCIForMetric:
    """Test automatic CI calculation for different metric types"""
    
    def test_binary_metric_detection(self):
        """Test that binary metrics use Wilson method"""
        ci = calculate_ci_for_metric(
            metric_name="containment_rate",
            successes=42,
            trials=50,
            confidence=0.95
        )
        
        assert ci.method == "wilson"
        assert ci.sample_size == 50
    
    def test_continuous_metric_detection(self):
        """Test that continuous metrics use appropriate method"""
        values = [2.1, 2.3, 1.8, 2.5, 2.0]
        ci = calculate_ci_for_metric(
            metric_name="latency_p95",
            values=values,
            confidence=0.95
        )
        
        # Should use bootstrap for small samples
        assert ci.method in ["normal", "bootstrap"]
        assert ci.sample_size == 5
    
    def test_forced_method(self):
        """Test forcing a specific method"""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        ci = calculate_ci_for_metric(
            metric_name="custom_metric",
            values=values,
            method=CIMethod.BOOTSTRAP,
            confidence=0.95
        )
        
        assert ci.method == "bootstrap"


class TestCompareMetricsWithCI:
    """Test metric comparison using confidence intervals"""
    
    def test_non_overlapping_cis(self):
        """Test comparison with non-overlapping CIs (significant)"""
        ci1 = wilson_score_interval(successes=90, trials=100, confidence=0.95)
        ci2 = wilson_score_interval(successes=70, trials=100, confidence=0.95)
        
        comparison = compare_metrics_with_ci(ci1, ci2, "test_metric")
        
        assert comparison["statistically_significant"] == True
        assert comparison["difference"] > 0
    
    def test_overlapping_cis(self):
        """Test comparison with overlapping CIs (not significant)"""
        ci1 = wilson_score_interval(successes=43, trials=50, confidence=0.95)
        ci2 = wilson_score_interval(successes=42, trials=50, confidence=0.95)
        
        comparison = compare_metrics_with_ci(ci1, ci2, "test_metric")
        
        assert comparison["statistically_significant"] == False
    
    def test_practical_significance(self):
        """Test practical significance detection"""
        ci1 = wilson_score_interval(successes=45, trials=50, confidence=0.95)
        ci2 = wilson_score_interval(successes=40, trials=50, confidence=0.95)
        
        comparison = compare_metrics_with_ci(ci1, ci2, "test_metric")
        
        # Should detect practical significance (10% difference)
        assert comparison["practically_significant"] == True


class TestCIIntegration:
    """Test CI integration with evaluation framework"""
    
    def test_ci_dict_format(self):
        """Test that CI converts to dict properly"""
        ci = wilson_score_interval(successes=42, trials=50, confidence=0.95)
        ci_dict = ci.to_dict()
        
        assert "point_estimate" in ci_dict
        assert "lower_bound" in ci_dict
        assert "upper_bound" in ci_dict
        assert "confidence_level" in ci_dict
        assert "sample_size" in ci_dict
        assert "margin_of_error" in ci_dict
        assert "method" in ci_dict
        assert "interpretation" in ci_dict
    
    def test_ci_string_format(self):
        """Test that CI converts to string properly"""
        ci = wilson_score_interval(successes=42, trials=50, confidence=0.95)
        ci_str = str(ci)
        
        assert "0.840" in ci_str  # Point estimate
        assert "[" in ci_str and "]" in ci_str  # CI bounds
        assert "95" in ci_str  # Confidence level
        assert "n=50" in ci_str  # Sample size


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

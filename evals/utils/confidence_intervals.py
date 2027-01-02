"""
Confidence Interval Calculations for Evaluation Metrics

Provides statistical confidence intervals to quantify uncertainty in evaluation results.
Particularly important for:
- Small sample sizes
- Close performance comparisons
- High-stakes deployment decisions
"""

import math
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class CIMethod(Enum):
    """Methods for calculating confidence intervals"""
    NORMAL = "normal"              # Normal approximation (large samples)
    WILSON = "wilson"              # Wilson score interval (binomial proportions)
    BOOTSTRAP = "bootstrap"        # Bootstrap resampling (general purpose)
    BINOMIAL = "binomial"          # Exact binomial (small samples)


@dataclass
class ConfidenceInterval:
    """Container for confidence interval results"""
    point_estimate: float
    lower_bound: float
    upper_bound: float
    confidence_level: float
    sample_size: int
    margin_of_error: float
    method: str
    interpretation: str
    
    def __str__(self) -> str:
        """Human-readable representation"""
        return (
            f"{self.point_estimate:.3f} "
            f"[{self.lower_bound:.3f}, {self.upper_bound:.3f}] "
            f"({self.confidence_level*100:.0f}% CI, n={self.sample_size})"
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "point_estimate": round(self.point_estimate, 4),
            "lower_bound": round(self.lower_bound, 4),
            "upper_bound": round(self.upper_bound, 4),
            "confidence_level": self.confidence_level,
            "sample_size": self.sample_size,
            "margin_of_error": round(self.margin_of_error, 4),
            "method": self.method,
            "interpretation": self.interpretation
        }


def wilson_score_interval(
    successes: int,
    trials: int,
    confidence: float = 0.95
) -> ConfidenceInterval:
    """
    Calculate Wilson score interval for binomial proportion
    
    Better than normal approximation for small samples or extreme proportions.
    Recommended for accuracy, pass rates, and other binary metrics.
    
    Args:
        successes: Number of successes
        trials: Total number of trials
        confidence: Confidence level (default 0.95 for 95% CI)
        
    Returns:
        ConfidenceInterval object
    """
    if trials == 0:
        return ConfidenceInterval(
            point_estimate=0.0,
            lower_bound=0.0,
            upper_bound=0.0,
            confidence_level=confidence,
            sample_size=0,
            margin_of_error=0.0,
            method="wilson",
            interpretation="No data available"
        )
    
    # Point estimate
    p = successes / trials
    
    # Z-score for confidence level
    z = _z_score(confidence)
    
    # Wilson score interval formula
    denominator = 1 + z**2 / trials
    center = (p + z**2 / (2 * trials)) / denominator
    margin = (z / denominator) * math.sqrt(p * (1 - p) / trials + z**2 / (4 * trials**2))
    
    lower = max(0.0, center - margin)
    upper = min(1.0, center + margin)
    
    # Interpretation
    interpretation = _interpret_binomial_ci(p, lower, upper, trials)
    
    return ConfidenceInterval(
        point_estimate=p,
        lower_bound=lower,
        upper_bound=upper,
        confidence_level=confidence,
        sample_size=trials,
        margin_of_error=margin,
        method="wilson",
        interpretation=interpretation
    )


def normal_interval(
    values: List[float],
    confidence: float = 0.95
) -> ConfidenceInterval:
    """
    Calculate confidence interval using normal approximation
    
    Appropriate for continuous metrics (latency, scores) with reasonable sample sizes.
    Assumes approximately normal distribution.
    
    Args:
        values: List of numeric values
        confidence: Confidence level (default 0.95 for 95% CI)
        
    Returns:
        ConfidenceInterval object
    """
    n = len(values)
    
    if n == 0:
        return ConfidenceInterval(
            point_estimate=0.0,
            lower_bound=0.0,
            upper_bound=0.0,
            confidence_level=confidence,
            sample_size=0,
            margin_of_error=0.0,
            method="normal",
            interpretation="No data available"
        )
    
    if n == 1:
        return ConfidenceInterval(
            point_estimate=values[0],
            lower_bound=values[0],
            upper_bound=values[0],
            confidence_level=confidence,
            sample_size=1,
            margin_of_error=0.0,
            method="normal",
            interpretation="Single observation - no confidence interval"
        )
    
    # Calculate mean and standard error
    mean = sum(values) / n
    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    std_error = math.sqrt(variance / n)
    
    # T-score for small samples, Z-score for large samples
    if n < 30:
        # Use t-distribution approximation
        t = _t_score(confidence, n - 1)
        margin = t * std_error
    else:
        # Use normal distribution
        z = _z_score(confidence)
        margin = z * std_error
    
    lower = mean - margin
    upper = mean + margin
    
    # Interpretation
    interpretation = _interpret_continuous_ci(mean, lower, upper, n)
    
    return ConfidenceInterval(
        point_estimate=mean,
        lower_bound=lower,
        upper_bound=upper,
        confidence_level=confidence,
        sample_size=n,
        margin_of_error=margin,
        method="normal",
        interpretation=interpretation
    )


def bootstrap_interval(
    values: List[float],
    confidence: float = 0.95,
    n_iterations: int = 10000
) -> ConfidenceInterval:
    """
    Calculate confidence interval using bootstrap resampling
    
    Non-parametric method that works for any distribution.
    More computationally expensive but makes no assumptions about data distribution.
    
    Args:
        values: List of numeric values
        confidence: Confidence level (default 0.95 for 95% CI)
        n_iterations: Number of bootstrap samples (default 10000)
        
    Returns:
        ConfidenceInterval object
    """
    import random
    
    n = len(values)
    
    if n == 0:
        return ConfidenceInterval(
            point_estimate=0.0,
            lower_bound=0.0,
            upper_bound=0.0,
            confidence_level=confidence,
            sample_size=0,
            margin_of_error=0.0,
            method="bootstrap",
            interpretation="No data available"
        )
    
    # Point estimate
    mean = sum(values) / n
    
    if n == 1:
        return ConfidenceInterval(
            point_estimate=mean,
            lower_bound=mean,
            upper_bound=mean,
            confidence_level=confidence,
            sample_size=1,
            margin_of_error=0.0,
            method="bootstrap",
            interpretation="Single observation - no confidence interval"
        )
    
    # Bootstrap resampling
    bootstrap_means = []
    for _ in range(n_iterations):
        sample = [random.choice(values) for _ in range(n)]
        bootstrap_means.append(sum(sample) / n)
    
    # Calculate percentiles
    bootstrap_means.sort()
    alpha = 1 - confidence
    lower_idx = int(alpha / 2 * n_iterations)
    upper_idx = int((1 - alpha / 2) * n_iterations)
    
    lower = bootstrap_means[lower_idx]
    upper = bootstrap_means[upper_idx]
    margin = (upper - lower) / 2
    
    # Interpretation
    interpretation = _interpret_continuous_ci(mean, lower, upper, n)
    
    return ConfidenceInterval(
        point_estimate=mean,
        lower_bound=lower,
        upper_bound=upper,
        confidence_level=confidence,
        sample_size=n,
        margin_of_error=margin,
        method="bootstrap",
        interpretation=interpretation
    )


def calculate_ci_for_metric(
    metric_name: str,
    values: Optional[List[float]] = None,
    successes: Optional[int] = None,
    trials: Optional[int] = None,
    confidence: float = 0.95,
    method: Optional[CIMethod] = None
) -> ConfidenceInterval:
    """
    Calculate confidence interval for a metric, automatically selecting appropriate method
    
    Args:
        metric_name: Name of the metric
        values: List of numeric values (for continuous metrics)
        successes: Number of successes (for binary metrics)
        trials: Total trials (for binary metrics)
        confidence: Confidence level
        method: Force specific method (optional)
        
    Returns:
        ConfidenceInterval object
    """
    # Determine if metric is binary (proportion) or continuous
    binary_metrics = [
        "containment_rate", "fcr_rate", "tool_accuracy", 
        "hallucination_rate", "policy_compliance", "toxicity_score",
        "bias_score", "pass_rate", "accuracy"
    ]
    
    is_binary = any(m in metric_name.lower() for m in binary_metrics)
    
    # Use provided method or select automatically
    if method is None:
        if is_binary and successes is not None and trials is not None:
            method = CIMethod.WILSON
        elif values is not None:
            method = CIMethod.NORMAL if len(values) >= 30 else CIMethod.BOOTSTRAP
        else:
            raise ValueError("Must provide either 'values' or 'successes' and 'trials'")
    
    # Calculate CI based on method
    if method == CIMethod.WILSON:
        if successes is None or trials is None:
            raise ValueError("Wilson method requires 'successes' and 'trials'")
        return wilson_score_interval(successes, trials, confidence)
    
    elif method == CIMethod.NORMAL:
        if values is None:
            raise ValueError("Normal method requires 'values'")
        return normal_interval(values, confidence)
    
    elif method == CIMethod.BOOTSTRAP:
        if values is None:
            raise ValueError("Bootstrap method requires 'values'")
        return bootstrap_interval(values, confidence, n_iterations=10000)
    
    else:
        raise ValueError(f"Unsupported method: {method}")


def compare_metrics_with_ci(
    metric1: ConfidenceInterval,
    metric2: ConfidenceInterval,
    metric_name: str = "metric"
) -> Dict[str, Any]:
    """
    Compare two metrics using their confidence intervals
    
    Determines if difference is statistically significant.
    
    Args:
        metric1: First metric's confidence interval
        metric2: Second metric's confidence interval
        metric_name: Name of metric for reporting
        
    Returns:
        Dict with comparison results
    """
    diff = metric1.point_estimate - metric2.point_estimate
    
    # Check if intervals overlap
    overlap = not (metric1.lower_bound > metric2.upper_bound or 
                   metric2.lower_bound > metric1.upper_bound)
    
    # Determine statistical significance
    if not overlap:
        significant = True
        conclusion = (
            f"{metric_name} difference is statistically significant "
            f"(CIs do not overlap)"
        )
    else:
        # Intervals overlap - calculate overlap amount
        overlap_start = max(metric1.lower_bound, metric2.lower_bound)
        overlap_end = min(metric1.upper_bound, metric2.upper_bound)
        overlap_size = overlap_end - overlap_start
        
        # If difference is large relative to overlap, may still be significant
        if abs(diff) > overlap_size:
            significant = True
            conclusion = (
                f"{metric_name} difference is likely significant "
                f"(large difference despite CI overlap)"
            )
        else:
            significant = False
            conclusion = (
                f"{metric_name} difference is not statistically significant "
                f"(CIs overlap substantially)"
            )
    
    # Practical significance
    practical_threshold = 0.05  # 5% difference
    practically_significant = abs(diff) >= practical_threshold
    
    return {
        "metric_name": metric_name,
        "metric1_estimate": metric1.point_estimate,
        "metric1_ci": [metric1.lower_bound, metric1.upper_bound],
        "metric2_estimate": metric2.point_estimate,
        "metric2_ci": [metric2.lower_bound, metric2.upper_bound],
        "difference": diff,
        "statistically_significant": significant,
        "practically_significant": practically_significant,
        "conclusion": conclusion,
        "recommendation": _comparison_recommendation(
            diff, significant, practically_significant
        )
    }


def _z_score(confidence: float) -> float:
    """Get Z-score for confidence level"""
    # Common confidence levels
    z_scores = {
        0.90: 1.645,
        0.95: 1.960,
        0.99: 2.576,
        0.999: 3.291
    }
    return z_scores.get(confidence, 1.960)


def _t_score(confidence: float, df: int) -> float:
    """
    Approximate T-score for confidence level and degrees of freedom
    
    Uses lookup table for common values. For precise calculations,
    use scipy.stats.t.ppf((1 + confidence) / 2, df)
    """
    # Approximation: for small df, use slightly larger than z-score
    z = _z_score(confidence)
    
    if df >= 30:
        return z
    elif df >= 20:
        return z * 1.05
    elif df >= 10:
        return z * 1.1
    else:
        return z * 1.2  # Conservative for small samples


def _interpret_binomial_ci(
    p: float,
    lower: float,
    upper: float,
    n: int
) -> str:
    """Generate interpretation for binomial CI"""
    width = upper - lower
    
    if n < 30:
        sample_note = f"Small sample size (n={n}) - wide confidence interval"
    elif n < 100:
        sample_note = f"Moderate sample size (n={n}) - reasonable precision"
    else:
        sample_note = f"Large sample size (n={n}) - high precision"
    
    if width < 0.1:
        precision = "very precise"
    elif width < 0.2:
        precision = "reasonably precise"
    else:
        precision = "imprecise"
    
    return f"{sample_note}. Estimate is {precision} (±{width/2:.3f})."


def _interpret_continuous_ci(
    mean: float,
    lower: float,
    upper: float,
    n: int
) -> str:
    """Generate interpretation for continuous CI"""
    width = upper - lower
    relative_width = width / abs(mean) if mean != 0 else width
    
    if n < 30:
        sample_note = f"Small sample size (n={n}) - less reliable estimate"
    elif n < 100:
        sample_note = f"Moderate sample size (n={n}) - reasonable reliability"
    else:
        sample_note = f"Large sample size (n={n}) - highly reliable"
    
    if relative_width < 0.1:
        precision = "very precise"
    elif relative_width < 0.3:
        precision = "reasonably precise"
    else:
        precision = "imprecise"
    
    return f"{sample_note}. Estimate is {precision} (±{width/2:.3f})."


def _comparison_recommendation(
    diff: float,
    statistically_significant: bool,
    practically_significant: bool
) -> str:
    """Generate recommendation for metric comparison"""
    if statistically_significant and practically_significant:
        if diff > 0:
            return "Metric 1 is meaningfully and significantly better than Metric 2"
        else:
            return "Metric 2 is meaningfully and significantly better than Metric 1"
    elif statistically_significant:
        return "Difference is statistically significant but may not be practically important"
    elif practically_significant:
        return "Difference is practically large but not statistically confirmed - collect more data"
    else:
        return "No significant difference detected - metrics are similar"


def format_ci_for_display(ci: ConfidenceInterval, metric_name: str = "") -> str:
    """
    Format confidence interval for display in reports
    
    Args:
        ci: ConfidenceInterval object
        metric_name: Optional metric name
        
    Returns:
        Formatted string
    """
    name_part = f"{metric_name}: " if metric_name else ""
    return (
        f"{name_part}{ci.point_estimate:.3f} "
        f"[{ci.lower_bound:.3f}-{ci.upper_bound:.3f}] "
        f"(n={ci.sample_size})"
    )

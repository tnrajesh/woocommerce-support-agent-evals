# Confidence Intervals in Evaluation

## Overview

Confidence intervals (CIs) quantify the uncertainty in evaluation metrics, helping you make more reliable deployment decisions. They're particularly important when:

- **Small sample sizes**: With fewer test cases, individual results carry more weight
- **Close performance comparisons**: When comparing models that score similarly
- **High-stakes decisions**: Before deploying to production or choosing between systems
- **Stakeholder reporting**: Communicating uncertainty transparently

## What is a Confidence Interval?

A confidence interval provides a range of plausible values for a metric. For example:

```
Containment Rate: 0.85 [0.82, 0.88] (95% CI, n=50)
```

This means:
- Point estimate: 85% containment rate
- 95% confident the true rate is between 82% and 88%
- Based on 50 test cases

## How It Works

### For Binary Metrics (Pass/Fail, Accuracy)

Uses **Wilson Score Interval** - better than normal approximation for:
- Small samples
- Extreme proportions (very high or low)
- Binary outcomes (containment rate, FCR rate, tool accuracy)

**Example:**
```python
# 42 out of 50 tests contained the query
containment_rate = 42/50 = 0.84
CI = [0.72, 0.92]  # Wide due to small sample

# 840 out of 1000 tests contained the query  
containment_rate = 840/1000 = 0.84
CI = [0.82, 0.86]  # Narrow with large sample
```

### For Continuous Metrics (Latency, Scores)

Uses **Normal Approximation** (large samples) or **Bootstrap** (small samples):
- Normal: Fast, assumes normal distribution
- Bootstrap: Slower, no distribution assumptions

**Example:**
```python
# Latency measurements: [2.1, 2.3, 1.8, 2.5, 2.0]
mean_latency = 2.14s
CI = [1.75, 2.53]  # Wide due to variability and small n

# 100 latency measurements
mean_latency = 2.14s  
CI = [2.05, 2.23]  # Much narrower
```

## Integration in Your Framework

### 1. Automatic CI Calculation

CIs are automatically calculated when you generate reports:

```bash
# Run tests
pytest tests/

# Generate report with CIs
python -m evals.pipelines.report_generator \
    --input-dir reports \
    --output reports/aggregated_metrics.json \
    --output-html reports/report.html
```

### 2. Quality Gates with CIs

Quality gates now consider confidence intervals:

```python
# If point estimate passes but CI crosses threshold
# → Conservative decision: treat as failure for BLOCKER/CRITICAL

# Example:
Containment Rate: 0.86 [0.83, 0.89]
Threshold: 0.85
Status: PASS (point estimate > threshold, lower bound > threshold)

Containment Rate: 0.86 [0.82, 0.90]  
Threshold: 0.85
Status: FAIL (CI crosses threshold → uncertainty → conservative)
```

### 3. Comparing Evaluation Runs

Use the comparison script to determine if changes are significant:

```bash
python scripts/compare_evaluations.py \
    --baseline reports/baseline_metrics.json \
    --candidate reports/new_metrics.json \
    --output reports/comparison.json
```

**Output:**
```
Containment Rate:
  Baseline: 0.85 [0.82, 0.88]
  Candidate: 0.87 [0.84, 0.90]
  Difference: +0.02
  Conclusion: No significant difference (CIs overlap)
  
FCR Rate:
  Baseline: 0.70 [0.65, 0.75]
  Candidate: 0.80 [0.76, 0.84]  
  Difference: +0.10
  Conclusion: Significantly better (CIs do not overlap)
```

## Interpreting Confidence Intervals

### Width and Precision

**Narrow CI** (high precision):
- Large sample size
- Low variability
- Reliable estimate

```
0.85 [0.83, 0.87]  ← Very precise (±0.02)
```

**Wide CI** (low precision):
- Small sample size
- High variability
- Less reliable estimate

```
0.85 [0.75, 0.95]  ← Imprecise (±0.10)
```

### Statistical vs Practical Significance

**Statistically Significant** = CIs don't overlap
- Difference is real, not due to chance
- But may be too small to matter

**Practically Significant** = Difference is large enough to matter
- E.g., 5% improvement in containment rate
- May not be statistically confirmed yet

**Ideal**: Both statistically AND practically significant

### Decision Matrix

| Point Estimate | CI Crosses Threshold | Sample Size | Decision |
|---------------|---------------------|-------------|----------|
| Above threshold | No | Any | ✅ PASS |
| Above threshold | Yes | Large (n>100) | ✅ PASS (cautiously) |
| Above threshold | Yes | Small (n<30) | ❌ FAIL (too uncertain) |
| Below threshold | Any | Any | ❌ FAIL |

## Sample Size Recommendations

### Minimum Sample Sizes

For reliable confidence intervals:

| Metric Type | Minimum n | Recommended n | Reasoning |
|------------|-----------|---------------|-----------|
| Binary (accuracy, rates) | 30 | 100+ | Normal approximation valid |
| Continuous (latency, scores) | 20 | 50+ | Central limit theorem |
| Rare events (hallucinations) | 100 | 500+ | Need enough positive cases |

### When You Have Small Samples

If you're stuck with small n:

1. **Use bootstrap CIs** - more accurate for small samples
2. **Report uncertainty clearly** - "Based on only 15 tests..."
3. **Be conservative** - Use CI lower bound for pass/fail decisions
4. **Plan to collect more data** - Before making high-stakes decisions

## Code Examples

### Calculate CI Manually

```python
from evals.utils.confidence_intervals import calculate_ci_for_metric

# For binary metric (e.g., containment rate)
ci = calculate_ci_for_metric(
    metric_name="containment_rate",
    successes=42,
    trials=50,
    confidence=0.95
)
print(ci)  # 0.840 [0.718, 0.920] (95% CI, n=50)

# For continuous metric (e.g., latency)
latencies = [2.1, 2.3, 1.8, 2.5, 2.0, 1.9, 2.2]
ci = calculate_ci_for_metric(
    metric_name="latency_p95",
    values=latencies,
    confidence=0.95
)
print(ci)  # 2.114 [1.756, 2.472] (95% CI, n=7)
```

### Compare Two Metrics

```python
from evals.utils.confidence_intervals import compare_metrics_with_ci

comparison = compare_metrics_with_ci(
    metric1=ci_new_model,
    metric2=ci_baseline,
    metric_name="containment_rate"
)

print(comparison["conclusion"])
print(comparison["recommendation"])
```

### Format for Display

```python
from evals.utils.confidence_intervals import format_ci_for_display

print(format_ci_for_display(ci, "Containment Rate"))
# Output: Containment Rate: 0.840 [0.718-0.920] (n=50)
```

## Best Practices

### 1. Always Report CIs

Don't just report point estimates:

❌ **Bad**: "Containment rate: 85%"  
✅ **Good**: "Containment rate: 85% [82%, 88%] (n=50)"

### 2. Use Consistent Confidence Levels

- **95% CI** - Standard for most decisions
- **99% CI** - For high-stakes/safety-critical
- **90% CI** - For exploratory analysis

### 3. Consider Sample Size

- Flag metrics with n < 30 as "preliminary"
- Collect more data for close calls
- Don't over-interpret noisy estimates

### 4. Report Both Types of Significance

```
FCR Rate improved from 70% to 75%
  Statistical: p < 0.05 (significant)
  Practical: +5% is meaningful for business
  Recommendation: Deploy the change
```

### 5. Update Baselines Regularly

- Re-establish baseline with new data
- CIs narrow as you collect more samples
- Track performance over time

## Troubleshooting

### "CI is too wide"

**Problem**: Confidence interval spans from 0.6 to 0.95

**Solutions**:
1. Collect more test cases
2. Reduce variability in test conditions
3. Use stratified sampling

### "CIs overlap but point estimates differ"

**Problem**: New model: 0.80 [0.75, 0.85], Baseline: 0.75 [0.70, 0.80]

**Interpretation**: 
- Difference exists but not statistically confirmed
- Likely real improvement, need more data to confirm
- Consider practical significance

### "Bootstrap CI calculation is slow"

**Problem**: Takes too long for large datasets

**Solutions**:
1. Use normal approximation instead (if n > 30)
2. Reduce bootstrap iterations (default 10,000)
3. Cache results for repeated comparisons

## FAQ

**Q: Why use Wilson over normal approximation?**  
A: Wilson is more accurate for small samples and extreme proportions (near 0 or 1).

**Q: When should I use bootstrap?**  
A: For continuous metrics with n < 30 or non-normal distributions.

**Q: What if I only have 10 test cases?**  
A: Report CI but acknowledge high uncertainty. Don't make production decisions on n=10.

**Q: Can CI be used for A/B testing?**  
A: Yes! Compare CIs from A and B. Non-overlapping = significant difference.

**Q: Do CIs account for test case difficulty?**  
A: No. CI assumes test cases are representative. Ensure good test distribution.

## References

- Wilson, E. B. (1927). "Probable inference, the law of succession, and statistical inference"
- Efron, B. (1979). "Bootstrap methods: Another look at the jackknife"
- Neyman, J. (1937). "Outline of a theory of statistical estimation"

## Related Documentation

- [Quality Gates](quality_gates.md)
- [Report Generation](report_generation.md)
- [Statistical Testing](statistical_testing.md)

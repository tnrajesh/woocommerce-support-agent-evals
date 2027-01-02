# Confidence Intervals - Quick Start Guide

## What Are Confidence Intervals?

Confidence intervals tell you how reliable your evaluation metrics are.

**Example:**
```
Containment Rate: 85% ± 3% (95% CI)
```

This means you're 95% confident the true containment rate is between 82% and 88%.

## When Do They Matter?

### ✅ Critical Scenarios

1. **Small test sets** (< 100 cases)
   - Individual results have more impact
   - Higher uncertainty in metrics

2. **Close performance** (< 5% difference)
   - Need to know if difference is real or noise
   - Avoid false conclusions

3. **Production decisions**
   - Deploying new models
   - Choosing between systems
   - Setting performance baselines

4. **Stakeholder reports**
   - Transparent uncertainty communication
   - Credible decision-making

### ❌ Less Critical

1. **Very large datasets** (1000+ cases)
   - CIs become very narrow
   - Point estimates are reliable

2. **Obvious differences** (95% vs 60%)
   - Don't need statistics to see difference
   - Decision is clear

3. **Rapid iteration**
   - Quick directional feedback
   - Statistical rigor can wait

## Quick Usage

### 1. Run Evaluations with CIs

CIs are automatically calculated in reports:

```bash
# Run tests
pytest tests/

# Generate report (includes CIs automatically)
python -m evals.pipelines.report_generator \
    --input-dir reports \
    --output reports/metrics.json \
    --output-html reports/report.html
```

### 2. View Results

**HTML Report:**
Open `reports/report.html` - CIs shown in metrics table

**JSON Output:**
```json
{
  "metrics": {
    "containment_rate": {
      "mean": 0.85,
      "confidence_interval": {
        "point_estimate": 0.85,
        "lower_bound": 0.82,
        "upper_bound": 0.88,
        "sample_size": 50
      }
    }
  }
}
```

### 3. Compare Two Runs

```bash
python scripts/compare_evaluations.py \
    --baseline reports/baseline_metrics.json \
    --candidate reports/new_metrics.json
```

**Output:**
```
✅ SIGNIFICANTLY IMPROVED:
  Containment Rate
    Baseline: 0.85 [0.82, 0.88]
    Candidate: 0.90 [0.87, 0.93]
    Difference: +0.05
    Conclusion: Significant improvement (CIs do not overlap)
```

## Interpreting Results

### Reading a Confidence Interval

```
Metric: 0.85 [0.82, 0.88] (95% CI, n=50)
         ^    ^           ^        ^
         |    |           |        |
      Point  Range    Confidence Sample
      Est.  of values  Level     Size
```

### Width = Precision

```
0.85 [0.83, 0.87]  ← Narrow = High precision (reliable)
0.85 [0.75, 0.95]  ← Wide = Low precision (uncertain)
```

### Quality Gate Decisions

| Situation | Lower Bound | Upper Bound | Decision |
|-----------|-------------|-------------|----------|
| Strong Pass | > threshold | > threshold | ✅ PASS |
| Strong Fail | < threshold | < threshold | ❌ FAIL |
| Uncertain | < threshold | > threshold | ⚠️ Depends on severity |

**Example:**

```
Threshold: 0.85

Case 1: 0.90 [0.87, 0.93]  → ✅ PASS (clearly above)
Case 2: 0.80 [0.75, 0.85]  → ❌ FAIL (clearly below)  
Case 3: 0.86 [0.82, 0.90]  → ⚠️ UNCERTAIN (crosses threshold)
```

For Case 3:
- **BLOCKER/CRITICAL rules**: Fail (be conservative)
- **WARNING rules**: Pass with note (acceptable risk)

## Common Patterns

### Pattern 1: Small Sample Warning

```
Containment Rate: 0.85 [0.72, 0.95] (n=20)
                                      ^^^^^^
                                      Too small!
```

**Action:** Collect more test cases (aim for n ≥ 50)

### Pattern 2: Overlapping CIs

```
Model A: 0.85 [0.82, 0.88]
Model B: 0.87 [0.84, 0.90]
         ^^^^ CIs overlap ^^^^
```

**Interpretation:** Difference exists but not statistically confirmed  
**Action:** Collect more data OR consider practical significance

### Pattern 3: Non-overlapping CIs

```
Model A: 0.85 [0.82, 0.88]
Model B: 0.92 [0.89, 0.95]
         ^^^^ No overlap ^^^^
```

**Interpretation:** B is significantly better than A  
**Action:** Confident to deploy Model B

### Pattern 4: Large Difference, Overlapping CIs

```
Model A: 0.70 [0.60, 0.80]
Model B: 0.85 [0.75, 0.95]
         ^^^^ 15% better but CIs overlap ^^^^
```

**Interpretation:** Practically significant, not statistically confirmed  
**Action:** Promising, but collect more data for confirmation

## Sample Size Guide

| Your Sample Size | Confidence Level | Action |
|-----------------|------------------|--------|
| n < 20 | 🔴 Very Low | Preliminary only, collect more |
| 20 ≤ n < 50 | 🟡 Low | Use bootstrap CI, be cautious |
| 50 ≤ n < 100 | 🟢 Moderate | Reasonable for most decisions |
| n ≥ 100 | 🟢 Good | Reliable estimates |
| n ≥ 200 | 🟢 Very Good | High confidence |

## Troubleshooting

### "My CI is too wide"

**Problem:**
```
Metric: 0.80 [0.60, 1.00]  ← Width = 0.40!
```

**Solutions:**
1. Collect more test cases
2. Reduce test variability
3. Use stratified sampling

### "Point estimates are close but CIs overlap"

**Problem:**
```
Model A: 0.80 [0.75, 0.85]
Model B: 0.83 [0.78, 0.88]  ← 3% better but overlapping
```

**Solutions:**
1. Collect more samples to narrow CIs
2. Consider practical significance (is 3% meaningful?)
3. Look at other metrics

### "CI crosses my threshold"

**Problem:**
```
Metric: 0.86 [0.82, 0.90]
Threshold: 0.85  ← Inside the CI!
```

**Solution:**
- For BLOCKER: Need more data or fail conservatively
- For WARNING: Accept with monitoring plan

## Code Examples

### Manual CI Calculation

```python
from evals.utils.confidence_intervals import calculate_ci_for_metric

# Binary metric (pass/fail)
ci = calculate_ci_for_metric(
    metric_name="containment_rate",
    successes=42,
    trials=50
)
print(ci)  # 0.840 [0.718, 0.920] (95% CI, n=50)

# Continuous metric (scores, latency)
scores = [0.85, 0.90, 0.88, 0.92, 0.87]
ci = calculate_ci_for_metric(
    metric_name="answer_correctness",
    values=scores
)
print(ci)  # 0.884 [0.852, 0.916] (95% CI, n=5)
```

### Compare Metrics

```python
from evals.utils.confidence_intervals import compare_metrics_with_ci

comparison = compare_metrics_with_ci(
    metric1=ci_new,
    metric2=ci_baseline,
    metric_name="containment_rate"
)

if comparison["statistically_significant"]:
    print(f"Significant change: {comparison['difference']:+.3f}")
else:
    print("No significant difference")
```

## Best Practices

### ✅ DO

- Report CIs alongside point estimates
- Use 95% CI as default
- Flag small samples (n < 30)
- Consider both statistical AND practical significance
- Collect more data for close decisions

### ❌ DON'T

- Report only point estimates
- Ignore sample size
- Over-interpret small samples
- Confuse statistical with practical significance
- Make production decisions on n < 30

## Next Steps

1. **Run the demo:**
   ```bash
   python examples/confidence_intervals_demo.py
   ```

2. **Read full documentation:**
   - [Detailed Guide](confidence_intervals.md)
   - [Quality Gates](quality_gates.md)

3. **Try with your data:**
   ```bash
   pytest tests/
   python -m evals.pipelines.report_generator --input-dir reports --output reports/metrics.json
   ```

4. **Compare evaluations:**
   ```bash
   python scripts/compare_evaluations.py --baseline old.json --candidate new.json
   ```

## Quick Reference

| Metric Type | Method | When to Use |
|-------------|--------|-------------|
| Binary (rates, accuracy) | Wilson | Always for proportions |
| Continuous, n ≥ 30 | Normal | Latency, scores (large samples) |
| Continuous, n < 30 | Bootstrap | Latency, scores (small samples) |

| Sample Size | Precision | Use Case |
|-------------|-----------|----------|
| < 30 | Low | Exploratory only |
| 30-100 | Moderate | Most decisions |
| 100+ | High | Production decisions |
| 200+ | Very High | Critical systems |

| CI Width | Meaning | Action |
|----------|---------|--------|
| < 0.10 | Precise | Reliable estimate |
| 0.10-0.20 | Moderate | Acceptable for most uses |
| > 0.20 | Imprecise | Need more data |

## Support

Questions? Check:
- [Full Documentation](confidence_intervals.md)
- [Examples](../examples/confidence_intervals_demo.py)
- [Comparison Script](../scripts/compare_evaluations.py)

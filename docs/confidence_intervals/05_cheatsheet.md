# Confidence Intervals Cheat Sheet

## Critical Understanding

**Sample size = per calculation level:**
- Overall metrics: n = total tests (e.g., 200)
- Per failure mode: n = tests in that mode (e.g., 25-50)
- Per mode × metric: n = mode-specific tests for that metric

**The trap:** Overall 85% ✅ can hide Technical 52% ❌  
**Solution:** Calculate CIs at BOTH levels

## Quick Commands

```bash
# Run evaluations with CIs (automatic)
pytest tests/
python -m evals.pipelines.report_generator --input-dir reports --output reports/metrics.json

# Analyze by failure mode (IMPORTANT!)
python scripts/analyze_by_failure_mode.py --metrics reports/metrics.json

# Compare two runs
python scripts/compare_evaluations.py --baseline old.json --candidate new.json

# See demo
python examples/confidence_intervals_demo.py --no-input

# Run CI tests
pytest tests/test_confidence_intervals.py -v
```

## CI Granularity Levels

```
Level 1: Overall (n=200)
  Containment: 85% [82%, 88%] ✅

Level 2: Per Failure Mode (n=25-50 each)
  shipping: 90% [78%, 96%] ✅
  returns:  88% [76%, 94%] ✅  
  technical: 52% [33%, 70%] ❌ ← Hidden problem!

Use BOTH levels for quality gates!
```

## Reading a CI

```
Metric: 0.85 [0.82, 0.88] (95% CI, n=50)
        ^^^^ ^^^^^^^^^^^  ^^^^^^  ^^^^^^
        Mean  CI bounds   Conf%   Sample
```

**Narrow CI** (< 0.10 width) = Precise, reliable  
**Wide CI** (> 0.20 width) = Imprecise, need more data

## Decision Matrix

| Point Est | Lower CI | Upper CI | vs Threshold | Decision |
|-----------|----------|----------|--------------|----------|
| 0.90 | 0.87 | 0.93 | > 0.85 | ✅ PASS |
| 0.80 | 0.75 | 0.85 | < 0.85 | ❌ FAIL |
| 0.86 | 0.82 | 0.90 | crosses 0.85 | ⚠️ UNCERTAIN |

For UNCERTAIN:
- **BLOCKER**: Fail (conservative)
- **WARNING**: Pass with monitoring

## Sample Size Guide

| n | Status | Action |
|---|--------|--------|
| < 20 | 🔴 | Collect more data |
| 20-50 | 🟡 | Use cautiously |
| 50-100 | 🟢 | Good |
| 100+ | 🟢 | Excellent |

## Comparing Runs

**CIs don't overlap** = Statistically significant  
**CIs overlap** = Not statistically confirmed  
**Difference > 5%** = Practically significant

Both statistical AND practical = Deploy with confidence

## Code Snippets

### Calculate CI
```python
from evals.utils.confidence_intervals import calculate_ci_for_metric

# Binary
ci = calculate_ci_for_metric(
    metric_name="containment_rate",
    successes=42, trials=50
)

# Continuous
ci = calculate_ci_for_metric(
    metric_name="latency",
    values=[2.1, 2.3, 1.8, 2.5]
)
```

### Compare Metrics
```python
from evals.utils.confidence_intervals import compare_metrics_with_ci

comparison = compare_metrics_with_ci(ci_new, ci_baseline, "metric_name")
print(comparison["statistically_significant"])
```

## Common Issues

### "CI is too wide"
- Collect more samples
- Reduce test variability
- Accept uncertainty or delay decision

### "CIs overlap but means differ"
- Collect more data to confirm
- Consider practical significance
- May be real but not yet confirmed

### "Small sample warning"
- Try to get n ≥ 50
- Use bootstrap for n < 30
- Be very cautious with n < 20

## Best Practices

✅ Always report: "85% [82%, 88%]" not just "85%"  
✅ Flag n < 30 as preliminary  
✅ Use 95% CI as default  
✅ Consider both statistical and practical significance  
✅ Collect more data for close decisions  

❌ Don't ignore sample size  
❌ Don't decide on n < 20  
❌ Don't confuse statistical with practical  

## Files to Check

- `docs/CI_QUICKSTART.md` - Quick guide
- `docs/confidence_intervals.md` - Full documentation
- `examples/confidence_intervals_demo.py` - Interactive demo
- `CONFIDENCE_INTERVALS_IMPLEMENTATION.md` - Implementation details

## When to Use CIs

**Critical:** Small samples (< 100), close comparisons (< 5% diff), production decisions, A/B tests, **PER-FAILURE-MODE analysis**  
**Less critical:** Large samples (1000+), obvious differences (> 20%), rapid prototyping

## Key Files

- **`docs/CI_GRANULARITY_GUIDE.md`** ⭐ START HERE for failure mode CIs
- **`scripts/analyze_by_failure_mode.py`** ⭐ Key analysis tool
- `docs/CI_QUICKSTART.md` - Quick guide  
- `docs/confidence_intervals.md` - Full documentation
- `CONFIDENCE_INTERVALS_IMPLEMENTATION.md` - Implementation details

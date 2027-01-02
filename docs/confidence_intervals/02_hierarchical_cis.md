# Confidence Intervals: Granularity Guide

## The Sample Size Question

**Q: Should CIs be calculated using overall test count or per failure mode?**

**A: BOTH! You need hierarchical CIs at multiple levels.**

## The Three Levels of CIs

### Level 1: Overall Metrics (Across All Tests)
**Sample size: Total test cases (e.g., n=200)**

```json
{
  "containment_rate": {
    "mean": 0.850,
    "confidence_interval": {
      "lower_bound": 0.820,
      "upper_bound": 0.880,
      "sample_size": 200
    }
  }
}
```

**Use for:** 
- High-level quality gates
- Stakeholder reporting
- Overall system health

### Level 2: Per Failure Mode (Most Important!)
**Sample size: Tests per failure mode (e.g., n=30-50 each)**

```json
{
  "by_failure_mode": {
    "shipping": {
      "containment_rate": {
        "mean": 0.900,
        "confidence_interval": {
          "lower_bound": 0.780,
          "upper_bound": 0.960,
          "sample_size": 40
        }
      }
    },
    "technical": {
      "containment_rate": {
        "mean": 0.520,
        "confidence_interval": {
          "lower_bound": 0.330,
          "upper_bound": 0.700,
          "sample_size": 25
        }
      }
    }
  }
}
```

**Use for:**
- Identifying weak spots
- Prioritizing improvements
- Ensuring balanced performance

### Level 3: Per Failure Mode × Per Metric
**Sample size: Tests measuring specific metric in specific failure mode**

```json
{
  "by_failure_mode": {
    "technical": {
      "metrics": {
        "containment_rate": {"mean": 0.52, "n": 25},
        "fcr_rate": {"mean": 0.45, "n": 20},
        "tool_accuracy": {"mean": 0.68, "n": 22}
      }
    }
  }
}
```

**Use for:**
- Deep dive debugging
- Understanding why a failure mode underperforms

## Why This Matters: Real Example

### Scenario: Misleading Overall Metrics

**Overall view (n=200):**
```
Containment Rate: 85% [82%, 88%] ✅
  → Looks great! Ship it!
```

**But per failure mode:**
```
Overall: 85% (n=200)

shipping (n=50):    90% [78%, 96%] ✅ Good
returns (n=45):     88% [76%, 94%] ✅ Good  
account (n=40):     86% [72%, 93%] ✅ Good
product (n=40):     92% [81%, 97%] ✅ Great
technical (n=25):   52% [33%, 70%] ❌ TERRIBLE!
```

**The problem:** Technical issues have only 52% containment, but:
1. Hidden in overall average (85%)
2. Only 25 test cases (small sample, wide CI)
3. Wide CI [33%, 70%] shows high uncertainty

**Decision impact:**
- Without per-failure-mode CIs: ✅ Deploy (looks fine)
- With per-failure-mode CIs: ❌ Block (technical issues broken)

## Sample Size Per Level

### Recommended Distribution

For 200 total test cases across 5 failure modes:

| Level | Sample Size | CI Width | Reliability |
|-------|-------------|----------|-------------|
| **Overall** | 200 | Narrow (~±3%) | High ✅ |
| **Per failure mode** | 30-50 each | Moderate (~±10%) | Medium 🟡 |
| **Per mode × metric** | 5-20 each | Wide (~±20%) | Low 🔴 |

### What This Means

**Level 1 (Overall):** Reliable for high-level decisions
```
Containment: 85% [82%, 88%] (n=200)
  ← Narrow CI, trustworthy overall metric
```

**Level 2 (Per failure mode):** Useful but needs care
```
Technical: 52% [33%, 70%] (n=25)
  ← Wide CI, uncertain but concerning
  → Action: Add more technical test cases
```

**Level 3 (Per mode × metric):** Very uncertain
```
Technical FCR: 45% [20%, 70%] (n=12)
  ← Very wide CI, treat as directional only
  → Action: Need 30+ cases for reliable CI
```

## Implementation in Your Framework

The updated framework now calculates CIs at all three levels:

```bash
# Generate report with hierarchical CIs
python -m evals.pipelines.report_generator \
    --input-dir reports \
    --output reports/metrics.json

# Analyze by failure mode
python scripts/analyze_by_failure_mode.py \
    --metrics reports/metrics.json
```

### Output Structure

```json
{
  "metrics": {
    "containment_rate": {
      "mean": 0.85,
      "confidence_interval": { ... },
      "sample_size": 200
    }
  },
  "by_failure_mode": {
    "shipping": {
      "tests": 50,
      "metrics": {
        "containment_rate": {
          "mean": 0.90,
          "confidence_interval": { ... },
          "sample_size": 50
        }
      }
    },
    "technical": {
      "tests": 25,
      "metrics": {
        "containment_rate": {
          "mean": 0.52,
          "confidence_interval": { ... },
          "sample_size": 25
        }
      }
    }
  }
}
```

## Quality Gate Strategy

### Two-Tier Quality Gates

**Tier 1: Overall Metrics (Blockers)**
```python
overall_containment >= 0.85
  ← Use overall n=200 for this
```

**Tier 2: Per Failure Mode (Critical)**
```python
for each failure_mode:
    if failure_mode.sample_size >= 20:
        assert failure_mode.containment >= 0.70
    else:
        flag_warning("Need more test cases")
```

**Example:**
```
✅ Overall: 85% [82%, 88%] → PASS

Per failure mode:
  ✅ shipping: 90% [78%, 96%] (n=50) → PASS
  ✅ returns: 88% [76%, 94%] (n=45) → PASS
  ✅ account: 86% [72%, 93%] (n=40) → PASS
  ✅ product: 92% [81%, 97%] (n=40) → PASS
  ❌ technical: 52% [33%, 70%] (n=25) → FAIL
      → BLOCKER: Technical issues below threshold
      → Action: Fix technical query handling
```

## Best Practices by Level

### Level 1: Overall Metrics

**Minimum sample size:** 100+ for reliable CIs

✅ DO:
- Use for quality gate thresholds
- Report to stakeholders
- Track trends over time

❌ DON'T:
- Use to identify specific problems
- Ignore per-failure-mode breakdown
- Accept n < 50 for production decisions

### Level 2: Per Failure Mode

**Minimum sample size:** 20+ per mode (30+ preferred)

✅ DO:
- Use to identify weak failure modes
- Flag modes with n < 20 for more testing
- Compare across modes to find issues
- Prioritize improvements based on this

❌ DON'T:
- Make hard quality gate decisions on n < 20
- Ignore wide CIs
- Assume all modes perform like the overall average

### Level 3: Per Mode × Metric

**Minimum sample size:** 15+ for directional, 30+ for decisions

✅ DO:
- Use for debugging specific problems
- Treat as directional indicators
- Combine with qualitative analysis

❌ DON'T:
- Make decisions on n < 15
- Ignore very wide CIs
- Over-interpret small differences

## Recommended Test Distribution

For a robust evaluation suite:

### Minimum Viable (200 tests)
```
5 failure modes × 40 tests each = 200 tests
  → n=40 per mode (moderate CIs)
  → n=200 overall (narrow CIs)
```

### Good (300 tests)
```
6 failure modes × 50 tests each = 300 tests
  → n=50 per mode (reasonable CIs)
  → n=300 overall (very narrow CIs)
```

### Excellent (500+ tests)
```
10 failure modes × 50+ tests each = 500+ tests
  → n=50+ per mode (narrow CIs)
  → n=500+ overall (extremely narrow CIs)
```

## Failure Mode Coverage

Ensure you have test cases for common WooCommerce support scenarios:

| Failure Mode | Example Queries | Target n |
|--------------|----------------|----------|
| **Shipping** | Tracking, delays, costs | 40+ |
| **Returns** | Return policy, refunds | 40+ |
| **Account** | Login, password, profile | 30+ |
| **Product** | Availability, specs, variants | 50+ |
| **Technical** | Site errors, bugs | 30+ |
| **Payment** | Payment methods, charges | 30+ |
| **Orders** | Order status, modifications | 40+ |

## Action Plan

### Step 1: Add Failure Mode Tags

Update your test cases to include failure mode metadata:

```python
@pytest.mark.parametrize("test_case", [
    {
        "query": "Where is my order?",
        "failure_mode": "shipping",  # ← Add this
        "expected_tools": ["get_order_status"]
    }
])
def test_shipping_query(test_case):
    # ... your test
```

### Step 2: Balance Your Test Distribution

Check current distribution:
```bash
python scripts/analyze_by_failure_mode.py --metrics reports/metrics.json
```

Look for:
- Failure modes with n < 20 (add more)
- Failure modes with n > 100 (might be over-tested)
- Missing failure modes (add coverage)

### Step 3: Set Granular Quality Gates

Update quality gates to check both levels:

```python
# Overall threshold (BLOCKER)
overall_containment >= 0.85

# Per failure mode thresholds (CRITICAL)
for each failure_mode with n >= 20:
    failure_mode.containment >= 0.70
```

### Step 4: Monitor and Iterate

Track CI widths over time:
- **Goal:** Get all failure modes to n ≥ 30
- **Monitor:** Flag modes where CI crosses threshold
- **Act:** Add test cases where CIs are too wide

## Common Questions

### Q: I have 200 total tests but only 15 for technical issues. What sample size should I use for technical CIs?

**A: n=15 for technical failure mode.** Each failure mode gets its own CI based on its sample size. The technical CI will be wider (less reliable) than overall CI.

```
Overall: 85% [82%, 88%] (n=200) ← Narrow, reliable
Technical: 52% [28%, 75%] (n=15) ← Wide, uncertain
```

### Q: Should I wait until I have 200 tests per failure mode?

**A: No!** 30-50 per mode is sufficient for reasonable CIs. Focus on balanced coverage rather than huge samples in one area.

```
Better:
  5 modes × 40 tests = 200 total
  → All modes have moderate CIs

Worse:
  1 mode × 200 tests = 200 total
  → One mode has narrow CI, others have none
```

### Q: Can I combine related failure modes to increase sample size?

**A: Only if they're truly similar.** Don't combine just to inflate n.

```
✅ OK to combine:
  "shipping_domestic" + "shipping_international" = "shipping"

❌ Don't combine:
  "shipping" + "returns" = "logistics"
  → These have different root causes
```

### Q: What if one failure mode consistently underperforms?

**A: This is exactly what per-mode CIs are meant to reveal!**

```
Technical: 52% [33%, 70%] (n=25)

Actions:
1. Add more technical test cases (target n=50)
2. Analyze why technical fails more
3. Improve agent's technical query handling
4. Set failure-mode-specific quality gate
5. Re-evaluate after improvements
```

## Summary

| Level | Sample Size | CI Width | Use For | Sample Required |
|-------|-------------|----------|---------|-----------------|
| **Overall** | All tests | Narrow | Quality gates, reporting | 100+ |
| **Per failure mode** | Tests per mode | Moderate | Finding weak spots | 30+ per mode |
| **Per mode × metric** | Mode-specific tests | Wide | Debugging | 20+ per combination |

**Key insight:** You need both overall AND per-failure-mode CIs. Overall metrics can hide problems in specific failure modes. Always analyze at both levels.

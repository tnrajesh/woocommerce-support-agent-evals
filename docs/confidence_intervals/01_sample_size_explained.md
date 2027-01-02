# CI Sample Size: The Complete Answer

## Your Question
> "We need CI only for >100 test cases? Should it be calculated per failure mode and metric? Test cases = overall or per failure mode?"

## The Complete Answer

### 1. CIs are MORE critical for SMALL samples (< 100)

**Common Misconception:** "I need CIs only when I have 100+ tests"

**Reality:** It's the opposite!

| Sample Size | CI Width | Need CIs? | Why |
|------------|----------|-----------|-----|
| **< 30** | Very Wide | 🔴 **CRITICAL** | High uncertainty - CI prevents bad decisions |
| **30-100** | Moderate | 🟡 **IMPORTANT** | Still uncertain - CI adds reliability |
| **100-500** | Narrow | 🟢 **USEFUL** | Helps comparisons, adds credibility |
| **> 500** | Very Narrow | ⚪ **Nice-to-have** | Point estimate already reliable |

**Example:**
```
n=20:  85% [64%, 95%]  ← WIDE - don't trust this!
n=200: 85% [82%, 88%]  ← NARROW - reliable
```

With only 20 tests, your "85%" could realistically be anywhere from 64% to 95%. **That's when you NEED the CI!**

### 2. Calculate CIs at MULTIPLE levels (hierarchical)

**You need BOTH:**

#### Level 1: Overall (n = total tests)
```json
{
  "containment_rate": {
    "mean": 0.850,
    "n": 200,
    "CI": [0.820, 0.880]
  }
}
```

#### Level 2: Per Failure Mode (n = tests per mode) ⭐ CRITICAL
```json
{
  "by_failure_mode": {
    "shipping": {"containment": 0.90, "n": 50, "CI": [0.78, 0.96]},
    "returns": {"containment": 0.88, "n": 45, "CI": [0.76, 0.94]},
    "account": {"containment": 0.86, "n": 40, "CI": [0.72, 0.93]},
    "product": {"containment": 0.92, "n": 40, "CI": [0.81, 0.97]},
    "technical": {"containment": 0.52, "n": 25, "CI": [0.33, 0.70]}
  }
}
```

### 3. Why both levels matter: Real example

**Scenario:** You have 200 tests distributed across failure modes

```
Overall view:
  Containment Rate: 85% [82%, 88%] (n=200)
  ✅ Looks great! Quality gate passes!

Per-failure-mode view:
  shipping (n=50):   90% [78%, 96%] ✅
  returns (n=45):    88% [76%, 94%] ✅
  account (n=40):    86% [72%, 93%] ✅
  product (n=40):    92% [81%, 97%] ✅
  technical (n=25):  52% [33%, 70%] ❌ HIDDEN PROBLEM!
```

**The Issue:**
- Overall metric (85%) passes your threshold (85%)
- But technical issues have only 52% containment!
- This is **hidden** in the overall average because there are fewer technical tests
- Without per-failure-mode CIs, you'd deploy a broken agent

### 4. Sample size per level explained

**Q: "I have 200 total tests. What's the sample size for CIs?"**

**A: Depends on which CI:**

| CI Type | Sample Size (n) | Example |
|---------|----------------|---------|
| Overall containment CI | 200 (all tests) | 85% [82%, 88%] |
| Technical mode containment CI | 25 (only technical tests) | 52% [33%, 70%] |
| Shipping mode containment CI | 50 (only shipping tests) | 90% [78%, 96%] |

Each failure mode gets its own CI based on **its** sample size, not the total.

### 5. Recommended test distribution

For robust evaluation with good CIs at both levels:

#### Minimum (200 tests)
```
5 failure modes × 40 tests each = 200 total

Per mode: n=40 (moderate CIs, acceptable)
Overall: n=200 (narrow CI, good)
```

#### Good (300 tests)
```
6 failure modes × 50 tests each = 300 total

Per mode: n=50 (reasonable CIs, good)
Overall: n=300 (very narrow CI, excellent)
```

#### Excellent (500+ tests)
```
10 failure modes × 50+ tests each = 500+ total

Per mode: n=50+ (narrow CIs, excellent)
Overall: n=500+ (extremely narrow CI, perfect)
```

### 6. Quality gate strategy with hierarchical CIs

**Two-tier approach:**

```python
# Tier 1: Overall quality gate (BLOCKER)
assert overall_containment >= 0.85  # Uses n=200

# Tier 2: Per-failure-mode quality gates (CRITICAL)
for failure_mode in failure_modes:
    if failure_mode.sample_size >= 20:
        assert failure_mode.containment >= 0.70
    else:
        flag_warning(f"{failure_mode}: Need more test cases")
```

**Example decision:**
```
✅ Tier 1: Overall 85% [82%, 88%] → PASS

Tier 2 per failure mode:
  ✅ shipping:  90% (n=50) → PASS
  ✅ returns:   88% (n=45) → PASS
  ✅ account:   86% (n=40) → PASS
  ✅ product:   92% (n=40) → PASS
  ❌ technical: 52% (n=25) → FAIL
  
DECISION: ❌ BLOCK DEPLOYMENT
Reason: Technical issues severely underperform (52% vs 70% threshold)
Action: Fix technical query handling before deploying
```

### 7. Implementation in your framework

The updated framework automatically calculates CIs at all levels:

```bash
# 1. Run tests with failure mode metadata
pytest tests/

# 2. Generate report (CIs calculated automatically)
python -m evals.pipelines.report_generator \
    --input-dir reports \
    --output reports/metrics.json

# 3. Analyze by failure mode (KEY STEP!)
python scripts/analyze_by_failure_mode.py \
    --metrics reports/metrics.json
```

Output shows:
- Overall metrics with CIs (n=200)
- Per-failure-mode metrics with CIs (n=25-50 each)
- Flags for small samples
- Warnings for underperforming modes

### 8. Action items for you

#### Immediate:
1. **Read `docs/CI_GRANULARITY_GUIDE.md`** - Full explanation
2. **Add failure mode tags** to your test cases:
   ```python
   test_metadata = {
       "failure_mode": "technical",  # Add this!
       "expected_containment": True
   }
   ```

3. **Check your current distribution:**
   ```bash
   python scripts/analyze_by_failure_mode.py --metrics reports/metrics.json
   ```

#### Ongoing:
1. **Ensure balanced coverage:** Aim for 30+ tests per failure mode
2. **Monitor both levels:** Overall AND per-failure-mode CIs
3. **Set two-tier quality gates:** Overall thresholds + per-mode thresholds
4. **Flag small samples:** Warn when n < 20 per mode

### 9. Key takeaways

✅ **CIs are MORE critical for small samples (< 100)**, not less  
✅ **Calculate CIs at BOTH overall and per-failure-mode levels**  
✅ **Sample size depends on the level:** overall uses total n, per-mode uses mode-specific n  
✅ **Overall metrics can hide problems** - always check per-failure-mode breakdown  
✅ **Quality gates should check both levels** to catch hidden issues  

❌ Don't think "CIs are only for large samples"  
❌ Don't rely only on overall metrics  
❌ Don't ignore wide CIs in per-failure-mode analysis  
❌ Don't make decisions when n < 20 per failure mode  

## Quick Reference

| Question | Answer |
|----------|--------|
| Need CIs for < 100 tests? | **YES! More critical than for large samples** |
| Calculate per failure mode? | **YES! This is critical for finding issues** |
| Sample size = overall or per mode? | **BOTH! Use appropriate n for each level** |
| Minimum per failure mode? | **20 (directional), 30+ (reliable)** |
| Can overall look good but mode bad? | **YES! This is why you need both levels** |

## Documentation

- **START HERE:** `docs/CI_GRANULARITY_GUIDE.md` - Hierarchical CIs explained
- **Quick ref:** `CI_CHEATSHEET.md` - One-page reference
- **Tool:** `scripts/analyze_by_failure_mode.py` - Automatic analysis
- **Deep dive:** `docs/confidence_intervals.md` - Full technical guide

---

**Bottom line:** You need CIs **especially** when you have small samples (< 100), and you need them calculated at **both** the overall level (using total n) and per-failure-mode level (using mode-specific n). Don't let a good overall metric hide problems in specific failure modes!

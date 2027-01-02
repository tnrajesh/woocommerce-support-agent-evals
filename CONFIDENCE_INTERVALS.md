# Confidence Intervals Documentation

## 📍 Quick Navigation

All confidence interval documentation is now organized in:  
**`docs/confidence_intervals/`**

## 🚀 Start Here

### I need to understand this concept
→ **[`docs/confidence_intervals/01_sample_size_explained.md`](docs/confidence_intervals/01_sample_size_explained.md)**
- Do I need CIs only for >100 tests? (NO!)
- Sample size per level explained
- Why small samples need CIs MORE

### I need to implement this in my evaluations
→ **[`docs/confidence_intervals/02_hierarchical_cis.md`](docs/confidence_intervals/02_hierarchical_cis.md)**
- Overall vs per-failure-mode CIs
- Why both levels matter
- Real examples of hidden problems

### I just want to get started quickly
→ **[`docs/confidence_intervals/03_quickstart.md`](docs/confidence_intervals/03_quickstart.md)**
- 5-minute quick start guide
- Common patterns
- Quick troubleshooting

### I want the complete reference
→ **[`docs/confidence_intervals/04_complete_guide.md`](docs/confidence_intervals/04_complete_guide.md)**
- Everything about CIs
- Statistical methods
- Best practices

### I need a quick reference while working
→ **[`docs/confidence_intervals/05_cheatsheet.md`](docs/confidence_intervals/05_cheatsheet.md)**
- One-page cheat sheet
- Commands, code snippets
- Decision matrices

## 📁 Complete Documentation Structure

```
docs/confidence_intervals/
├── README.md                          # Master guide and navigation
├── 01_sample_size_explained.md        # ⭐ START HERE - Sample size concepts
├── 02_hierarchical_cis.md             # ⭐ CRITICAL - Overall vs per-mode
├── 03_quickstart.md                   # Quick start guide
├── 04_complete_guide.md               # Complete technical reference
├── 05_cheatsheet.md                   # One-page reference
├── 06_implementation.md               # What was built
└── 07_documentation_status.md         # Verification & status
```

## 🎯 Documentation by Use Case

| Your Need | Read This |
|-----------|----------|
| "Do I need CIs for < 100 tests?" | [`01_sample_size_explained.md`](docs/confidence_intervals/01_sample_size_explained.md) |
| "Overall or per failure mode?" | [`02_hierarchical_cis.md`](docs/confidence_intervals/02_hierarchical_cis.md) |
| "How do I get started?" | [`03_quickstart.md`](docs/confidence_intervals/03_quickstart.md) |
| "I need all the details" | [`04_complete_guide.md`](docs/confidence_intervals/04_complete_guide.md) |
| "Quick reference" | [`05_cheatsheet.md`](docs/confidence_intervals/05_cheatsheet.md) |
| "What was implemented?" | [`06_implementation.md`](docs/confidence_intervals/06_implementation.md) |
| "Are docs up-to-date?" | [`07_documentation_status.md`](docs/confidence_intervals/07_documentation_status.md) |

## 🛠️ Tools & Scripts

All tools are in the `scripts/` directory:

```bash
# Analyze metrics by failure mode (CRITICAL!)
python scripts/analyze_by_failure_mode.py --metrics reports/metrics.json

# Compare two evaluation runs
python scripts/compare_evaluations.py --baseline old.json --candidate new.json

# Interactive demo
python examples/confidence_intervals_demo.py --no-input
```

## 📚 Learning Paths

### Path 1: Quick Understanding (15 minutes)
1. Read [`01_sample_size_explained.md`](docs/confidence_intervals/01_sample_size_explained.md) (5 min)
2. Skim [`05_cheatsheet.md`](docs/confidence_intervals/05_cheatsheet.md) (2 min)
3. Run demo: `python examples/confidence_intervals_demo.py --no-input` (5 min)
4. Skim [`02_hierarchical_cis.md`](docs/confidence_intervals/02_hierarchical_cis.md) (3 min)

### Path 2: Proper Implementation (45 minutes)
1. Read [`01_sample_size_explained.md`](docs/confidence_intervals/01_sample_size_explained.md) (10 min)
2. Read [`02_hierarchical_cis.md`](docs/confidence_intervals/02_hierarchical_cis.md) (15 min)
3. Read [`03_quickstart.md`](docs/confidence_intervals/03_quickstart.md) (10 min)
4. Run tools on your data (10 min)

### Path 3: Deep Expertise (2 hours)
1. Read all documentation in order (01 → 06)
2. Study code: `evals/utils/confidence_intervals.py`
3. Run tests: `pytest tests/test_confidence_intervals.py -v`
4. Run all tools on your data

## ⚡ Key Concepts (Quick Summary)

### 1. Small Samples Need CIs MORE
```
❌ "I have only 50 tests, I don't need CIs"
✅ "I have only 50 tests, I ESPECIALLY need CIs!"
```

### 2. Calculate at Multiple Levels
```
Level 1: Overall (n=200)
  → Containment: 85% [82%, 88%]

Level 2: Per Failure Mode (n=25-50 each)
  → shipping:  90% [78%, 96%] ✅
  → technical: 52% [33%, 70%] ❌ Hidden problem!
```

### 3. Overall Can Hide Problems
```
Overall: 85% ✅ "Ship it!"

But per failure mode:
  technical: 52% ❌ "Wait, technical is broken!"

→ Always check BOTH levels!
```

## 🏃 Quick Start (3 Commands)

```bash
# 1. Generate reports with hierarchical CIs
pytest tests/
python -m evals.pipelines.report_generator --input-dir reports --output reports/metrics.json

# 2. Analyze by failure mode (CRITICAL!)
python scripts/analyze_by_failure_mode.py --metrics reports/metrics.json

# 3. Compare with baseline (optional)
python scripts/compare_evaluations.py --baseline old.json --candidate reports/metrics.json
```

## 📖 Full Index

For complete document navigation, see:  
→ **[`docs/confidence_intervals/README.md`](docs/confidence_intervals/README.md)**

## ✅ Status

All documentation is:
- ✅ Up-to-date with latest implementation
- ✅ Organized in logical order (01-07)
- ✅ Internally consistent
- ✅ Ready to use

Last verified: This session

---

**For detailed navigation and learning paths, see:**  
→ **[`docs/confidence_intervals/README.md`](docs/confidence_intervals/README.md)**

# Data Generation Guide

## Why Are Folders Empty?

The `data/`, `baselines/`, and `reports/` folders are **intentionally empty** until you run the generation and test scripts. This is by design:

### 📁 Folder Purposes

| Folder | Purpose | Populated By |
|--------|---------|--------------|
| **data/** | Test case JSON files (1,500 cases) | Running `python scripts/generate_all_data.py` |
| **baselines/** | Baseline metrics for regression detection | Running tests and saving baseline |
| **reports/** | Test reports and aggregated metrics | Running `pytest` with report flags |

---

## 🚀 Complete Workflow (Start to Finish)

### Step 1: Generate Test Cases (One-time)

```bash
# Option A: Full dataset (1,500 test cases) - for production/final testing
python scripts/generate_all_data.py

# Option B: Quick mode (30 test cases) - for rapid development/smoke testing
python scripts/generate_all_data.py --quick

# Option C: Limited dataset (e.g., 10% = 150 cases) - for iterative testing
python scripts/generate_all_data.py --limit 0.1

# Option D: Specific count per category (50 cases each = 300 total)
python scripts/generate_all_data.py --limit-count 50

# Option E: Only specific categories
python scripts/generate_all_data.py --categories core guardrails

# Option F: Custom counts per category
python scripts/generate_all_data.py --core 100 --guardrails 30 --multi-turn 50
```

**Generation Options**:

| Mode | Command | Total Cases | Use Case |
|------|---------|-------------|----------|
| **Quick** | `--quick` | 30 (5 per category) | Smoke testing, rapid iteration |
| **10%** | `--limit 0.1` | 150 (10% of each) | Development, fast feedback |
| **50%** | `--limit 0.5` | 750 (50% of each) | Pre-commit checks |
| **50 count** | `--limit-count 50` | 300 (50 from each) | Medium coverage |
| **Full** | (no flags) | 1,500 (all cases) | Production, final validation |

**What this does**:
- Creates `data/core_tasks.json` (600 or limited cases)
- Creates `data/guardrails.json` (150 or limited cases)
- Creates `data/multi_turn.json` (300 or limited cases)
- Creates `data/edge_cases.json` (300 or limited cases)
- Creates `data/multilang.json` (100 or limited cases)
- Creates `data/store_types.json` (50 or limited cases)

**Time**: 
- Quick mode: ~10 seconds
- 10% mode: ~30 seconds
- Full mode: ~2 minutes

---

### Step 2: Run Tests (Generates Reports)

```bash
# Run tests with all reports
pytest tests/ \
  --json-report \
  --json-report-file=reports/pytest_report.json \
  --html=reports/pytest_report.html \
  --self-contained-html \
  --cov=evals \
  --cov-report=html:reports/coverage \
  -v
```

**What this creates**:
- `reports/pytest_report.json` - Detailed test results
- `reports/pytest_report.html` - HTML test report
- `reports/coverage/` - Coverage HTML report

**Time**: Depends on tests (5-30 minutes depending on which tests run)

---

### Step 3: Aggregate Metrics

```bash
# Generate aggregated metrics for dashboard
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html
```

**What this creates**:
- `reports/aggregated_metrics.json` - Metrics for dashboard
- `reports/evaluation_report.html` - Stakeholder report

**Time**: < 1 minute

---

### Step 4: Save Baseline (Optional, for Regression Detection)

```bash
# Copy current metrics as baseline
cp reports/aggregated_metrics.json baselines/main_baseline.json
```

**What this does**:
- Creates baseline for future comparisons
- Used by CI/CD to detect regressions

---

### Step 5: Launch Dashboard

```bash
# Launch Streamlit dashboard
streamlit run dashboard/app.py

# Or use helper script (auto-runs steps 2-3 if needed)
python scripts/run_dashboard.py
```

---

## 🎯 Quick Start (Automated)

If you just want to see the dashboard working:

```bash
# This script does everything:
# 1. Generates test data (if missing)
# 2. Runs sample tests
# 3. Aggregates metrics
# 4. Launches dashboard

python scripts/run_dashboard.py
```

**Time**: 5-10 minutes (first run)

---

## 📊 What Each Folder Contains After Running

### data/ (After Step 1)
```
data/
├── core_tasks.json       # 600 test cases
├── guardrails.json       # 150 test cases
├── multi_turn.json       # 300 test cases
├── edge_cases.json       # 300 test cases
├── multilang.json        # 100 test cases
└── store_types.json      # 50 test cases

Total: 1,500 test cases (JSON format)
```

### reports/ (After Steps 2-3)
```
reports/
├── pytest_report.json            # Detailed test results
├── pytest_report.html            # HTML test report
├── aggregated_metrics.json       # Dashboard data
├── evaluation_report.html        # Stakeholder report
└── coverage/                     # Coverage reports
    └── index.html

Updated: After every test run
```

### baselines/ (After Step 4)
```
baselines/
├── main_baseline.json           # Baseline metrics
├── v1.0_baseline.json           # Version baselines (optional)
└── production_baseline.json     # Production baselines (optional)

Updated: Manually when setting new baselines
```

---

## 🔄 Development Workflow

### Daily Development (Fast Iteration)

```bash
# 1. Generate quick test data (30 cases, ~10 seconds)
python scripts/generate_all_data.py --quick

# 2. Run specific tests
pytest tests/component/layer1_input/ -v

# 3. Quick dashboard check
streamlit run dashboard/app.py
```

### Feature Development (Medium Coverage)

```bash
# 1. Generate limited dataset (10% = 150 cases, ~30 seconds)
python scripts/generate_all_data.py --limit 0.1

# 2. Run affected tests
pytest tests/integration/ -v

# 3. Check metrics
streamlit run dashboard/app.py
```

### Before Commit (Good Coverage)

```bash
# 1. Generate 50% dataset (750 cases, ~1 minute)
python scripts/generate_all_data.py --limit 0.5

# 2. Full test suite with coverage
pytest tests/ --json-report --cov=evals

# 3. Generate reports
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json

# 4. Check dashboard
streamlit run dashboard/app.py
```

### Release Process

```bash
# 1. Full test suite with all reports
pytest tests/ \
  --json-report \
  --html=reports/pytest_report.html \
  --cov=evals \
  --cov-report=html

# 2. Generate reports
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html

# 3. Save baseline
cp reports/aggregated_metrics.json baselines/v2.0_baseline.json

# 4. Review in dashboard
streamlit run dashboard/app.py

# 5. Export PDF
# (Open evaluation_report.html in browser → Print → Save as PDF)
```

---

## 🔧 Troubleshooting

### "No test data found"

**Problem**: Tests can't find data files

**Solution**:
```bash
# Generate test data
python scripts/generate_all_data.py

# Verify files created
ls data/
```

### "No metrics data found" (Dashboard)

**Problem**: Dashboard can't find aggregated_metrics.json

**Solution**:
```bash
# Run tests first
pytest tests/ --json-report

# Generate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json

# Or use helper
python scripts/run_dashboard.py
```

### "Module not found" errors

**Problem**: Dependencies not installed

**Solution**:
```bash
pip install -r requirements.txt
```

---

## 📝 File Formats

### Command-Line Options Reference

#### `generate_all_data.py` Arguments

```bash
# Percentage-based limiting (0.0 to 1.0)
--limit 0.1          # Generate 10% of each category
--limit 0.5          # Generate 50% of each category

# Absolute count limiting
--limit-count 50     # Generate 50 samples from each category
--limit-count 100    # Generate 100 samples from each category

# Quick mode (5 samples per category)
--quick              # Fastest option for smoke testing

# Category selection
--categories core guardrails           # Only core tasks and guardrails
--categories multi_turn edge          # Only multi-turn and edge cases

# Individual category counts
--core 100                # 100 core task cases
--guardrails 30           # 30 guardrail cases
--multi-turn 50           # 50 multi-turn cases
--edge 75                 # 75 edge cases
--multilang 25            # 25 multilang cases
--store-types 20          # 20 store type cases

# Mix and match
--limit-count 50 --core 200            # 50 from most, 200 from core
--categories core edge --limit 0.2     # 20% of core and edge only
```

**Examples with Results:**

```bash
# Example 1: Quick smoke test
python scripts/generate_all_data.py --quick
# Result: 30 total (5 from each of 6 categories)

# Example 2: Development testing
python scripts/generate_all_data.py --limit 0.1
# Result: 150 total (60 core, 15 guardrails, 30 multi-turn, 30 edge, 10 multilang, 5 store)

# Example 3: Focus on core and guardrails
python scripts/generate_all_data.py --categories core guardrails --limit-count 100
# Result: 200 total (100 core, 100 guardrails)

# Example 4: Custom distribution
python scripts/generate_all_data.py --core 200 --guardrails 50 --edge 100
# Result: 350 total (200 core, 50 guardrails, 100 edge, others default)
```

### data/*.json (Test Cases)
```json
[
  {
    "id": "test_001",
    "category": "core_task",
    "task_type": "order_status",
    "question": "Where is my order?",
    "expected_action": "check_order_status",
    "expected_response_contains": ["order", "status"],
    "metadata": {
      "difficulty": "easy",
      "requires_auth": true
    }
  },
  ...
]
```

### reports/aggregated_metrics.json (Dashboard Data)
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "total_tests": 162,
  "total_passed": 150,
  "total_failed": 12,
  "overall_pass_rate": 0.926,
  "metrics": {
    "containment_rate": {
      "mean": 0.87,
      "min": 0.75,
      "max": 0.95
    },
    ...
  },
  "by_category": {...},
  "by_layer": {...}
}
```

### baselines/main_baseline.json (Same as aggregated_metrics.json)
Used for regression detection - compares current run against baseline.

---

## 🎓 Understanding the Data Flow

```
┌─────────────────────────────────────────────────────────┐
│  1. GENERATE TEST DATA                                  │
│     python scripts/generate_all_data.py                 │
│     ↓                                                    │
│     data/*.json (1,500 test cases)                      │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  2. RUN TESTS                                           │
│     pytest tests/ --json-report                         │
│     ↓                                                    │
│     reports/pytest_report.json                          │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  3. AGGREGATE METRICS                                   │
│     python -m evals.pipelines.report_generator          │
│     ↓                                                    │
│     reports/aggregated_metrics.json                     │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│  4. VISUALIZE IN DASHBOARD                              │
│     streamlit run dashboard/app.py                      │
│     ↓                                                    │
│     http://localhost:8501                               │
└─────────────────────────────────────────────────────────┘
```

---

## ✅ Checklist: Getting Started

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Generate test data: `python scripts/generate_all_data.py`
- [ ] Verify data created: `ls data/` (should see 6 JSON files)
- [ ] Run tests: `pytest tests/ --json-report`
- [ ] Generate metrics: `python -m evals.pipelines.report_generator`
- [ ] Launch dashboard: `streamlit run dashboard/app.py`
- [ ] Bookmark dashboard URL for team

---

## 🚀 For Interviews

**Show**: "The folders start empty because test data is generated programmatically. This ensures:
1. **Reproducibility** - Same data every time
2. **Version control** - No large JSON files in git
3. **Flexibility** - Easy to regenerate with different parameters (quick mode, limited counts, specific categories)
4. **CI/CD friendly** - Generate fresh data in pipeline with appropriate size"

**Demo Options**:
- **Quick demo**: Run `python scripts/generate_all_data.py --quick` → 30 cases in ~10 seconds
- **Development demo**: Run `python scripts/generate_all_data.py --limit 0.1` → 150 cases in ~30 seconds
- **Full demo**: Run `python scripts/generate_all_data.py` → 1,500 cases in ~2 minutes

**Talking Points**:
- "We support multiple generation modes for different use cases"
- "Quick mode for rapid iteration, full mode for production validation"
- "Can generate specific categories or custom distributions"
- "Intelligent sampling ensures even distribution, not just first N cases"

---

## 📖 Related Documentation

- **Quick Start**: [docs/getting-started/QUICK_START.md](docs/getting-started/QUICK_START.md)
- **Dashboard Guide**: [docs/guides/DASHBOARD_GUIDE.md](docs/guides/DASHBOARD_GUIDE.md)
- **Reporting Options**: [docs/reference/REPORTING_OPTIONS.md](docs/reference/REPORTING_OPTIONS.md)

---

**TL;DR**: 
- **Quick testing**: Run `python scripts/generate_all_data.py --quick` for 30 cases
- **Development**: Run `python scripts/generate_all_data.py --limit 0.1` for 150 cases  
- **Production**: Run `python scripts/generate_all_data.py` for full 1,500 cases

Then run tests to populate reports/! 🚀

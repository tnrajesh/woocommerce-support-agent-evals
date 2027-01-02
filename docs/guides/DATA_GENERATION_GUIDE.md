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
# Generate all 1,500 test cases
python scripts/generate_all_data.py
```

**What this does**:
- Creates `data/core_tasks.json` (600 cases)
- Creates `data/guardrails.json` (150 cases)
- Creates `data/multi_turn.json` (300 cases)
- Creates `data/edge_cases.json` (300 cases)
- Creates `data/multilang.json` (100 cases)
- Creates `data/store_types.json` (50 cases)

**Time**: ~2 minutes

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

### Daily Development

```bash
# 1. Generate test data (one-time)
python scripts/generate_all_data.py

# 2. Run specific tests
pytest tests/component/layer1_input/ -v

# 3. Quick dashboard check
streamlit run dashboard/app.py
```

### Before Commit

```bash
# Full test suite
pytest tests/ --json-report --cov=evals

# Generate reports
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json

# Check dashboard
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
3. **Flexibility** - Easy to regenerate with different parameters
4. **CI/CD friendly** - Generate fresh data in pipeline"

**Demo**: Run `python scripts/generate_all_data.py` and show 1,500 cases generated in ~2 minutes.

---

## 📖 Related Documentation

- **Quick Start**: [docs/getting-started/QUICK_START.md](docs/getting-started/QUICK_START.md)
- **Dashboard Guide**: [docs/guides/DASHBOARD_GUIDE.md](docs/guides/DASHBOARD_GUIDE.md)
- **Reporting Options**: [docs/reference/REPORTING_OPTIONS.md](docs/reference/REPORTING_OPTIONS.md)

---

**TL;DR**: Run `python scripts/generate_all_data.py` to populate data/, then run tests to populate reports/! 🚀

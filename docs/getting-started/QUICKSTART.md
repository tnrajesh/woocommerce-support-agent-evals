# Quick Start Guide

Get up and running with the evaluation framework in 5 minutes.

---

## ⚡ Installation

### Option 1: Poetry (Recommended)

```bash
# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Option 2: pip

```bash
# Create virtual environment
python -m venv .venv

# Activate it
# On Windows:
.venv\Scripts\activate
# On Unix/Mac:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## 🔑 Configuration

1. **Copy environment template**:
   ```bash
   cp .env.example .env
   ```

2. **Add your API keys** to `.env`:
   ```bash
   OPENAI_API_KEY=sk-your-key-here
   PINECONE_API_KEY=your-pinecone-key
   LANGCHAIN_API_KEY=your-langsmith-key
   ```

3. **Configure agent URL**:
   ```bash
   AGENT_BASE_URL=http://localhost:8000
   ```

---

## 🧪 Run Your First Test

### Smoke Test (30 seconds)
```bash
make smoke
```

This runs a single basic test to verify setup.

### Component Test (2 minutes)
```bash
pytest tests/component/layer1_input/test_input_guard.py -v
```

### Full Test Suite (10-15 minutes)
```bash
make test
```

---

## 📊 Generate Datasets

Before running full evaluations, generate test datasets:

```bash
# Full dataset (1,500 test cases) - ~2 minutes
python scripts/generate_all_data.py

# Quick mode for development (30 test cases) - ~10 seconds
python scripts/generate_all_data.py --quick

# Limited dataset (10% = 150 cases) - ~30 seconds
python scripts/generate_all_data.py --limit 0.1

# Specific categories only
python scripts/generate_all_data.py --categories core guardrails

# See all options
python scripts/generate_all_data.py --help
```

This creates:
- `data/core_tasks.json` - Core support tasks
- `data/guardrails.json` - Safety tests
- Individual category files

**Generation Options:**

| Mode | Command | Cases | Time | Use Case |
|------|---------|-------|------|----------|
| Quick | `--quick` | 30 | ~10s | Smoke testing |
| 10% | `--limit 0.1` | 150 | ~30s | Development |
| 50% | `--limit 0.5` | 750 | ~1m | Pre-commit |
| Full | (default) | 1,500 | ~2m | Production |

---

## 🎯 Run Specific Test Categories

```bash
# Test guardrails only
pytest -m guardrail -v

# Test multi-language support
pytest -m multilang -v

# Test specific layer
make test-layer1

# Test specific store type
pytest -m digital -v
```

---

## 📈 View Results

### Terminal Output
Tests display results directly in terminal with pass/fail status.

### Coverage Report
```bash
make test-cov
# Open reports/coverage/index.html in browser
```

### Metrics Report
```bash
make reports
# Open reports/test_report.html in browser
```

---

## 🚀 Run CI Pipeline Locally

Simulate the full CI/CD pipeline:

```bash
make ci-test
```

This runs:
1. Linting (black, ruff, mypy)
2. Component tests (all layers)
3. Integration tests
4. Coverage check (≥80%)
5. Regression detection

---

## 🔧 Common Issues

### Issue: `ModuleNotFoundError: No module named 'evals'`
**Solution**: Install dependencies or ensure virtual environment is activated.

```bash
poetry install
# or
pip install -r requirements.txt
```

### Issue: `ConnectionError` when running tests
**Solution**: Check `AGENT_BASE_URL` in `.env` or set `EVAL_MODE=true` for offline testing.

```bash
# In .env
EVAL_MODE=true  # Uses mock client instead of real API
```

### Issue: Test failures due to API rate limits
**Solution**: Reduce parallel workers or add delays.

```bash
# In .env
TEST_WORKERS=2  # Reduce from default 4

# Or run sequentially
pytest tests/ -v  # Without -n flag
```

### Issue: `langdetect` errors
**Solution**: Language detection can be flaky. Tests are designed to fail open.

```bash
# This is expected behavior - legitimate traffic is never blocked
```

---

## 📚 Next Steps

1. **Read the architecture**: [5-layer-architecture.md](5-layer-architecture.md)
2. **Understand metrics**: [docs/metrics.md](docs/metrics.md)
3. **Add test cases**: [CONTRIBUTING.md](CONTRIBUTING.md)
4. **Explore examples**: `tests/integration/test_core_tasks.py`

---

## 💡 Tips

### Faster Iteration
```bash
# Run specific test file
pytest tests/integration/test_core_tasks.py::test_order_status_query -v

# Run with less output
pytest tests/ -q

# Skip slow tests
pytest -m "not slow" -v
```

### Debug Mode
```bash
# Verbose output with full traceback
pytest tests/ -vv --tb=long

# Stop on first failure
pytest tests/ -x

# Drop into debugger on failure
pytest tests/ --pdb
```

### Parallel Execution
```bash
# Use all CPU cores
pytest tests/ -n auto

# Use specific number of workers
pytest tests/ -n 4
```

---

## 🔍 Drift Detection (NEW!)

Test production drift detection locally:

```bash
# Install scipy (required for statistical tests)
pip install scipy

# Run drift detection tests
pytest tests/test_drift_detection.py -v

# Try interactive demo
python examples/drift_detection_demo.py

# Generate baseline from evaluation results
python scripts/generate_baseline.py \
  --input results/eval_latest.json \
  --output baselines/baseline_2024_01.json

# Check for drift
python scripts/check_drift.py \
  --baseline baselines/baseline_latest.json \
  --current results/eval_latest.json
```

**Features:**
- Metric drift (accuracy, latency, FCR)
- Data drift (query distribution changes)
- Statistical significance testing
- Hierarchical analysis (overall + per-failure-mode)
- CI/CD integration

See [Production Drift Handling Guide](../guides/PRODUCTION_DRIFT_HANDLING.md) for complete workflows.

---

## 🆘 Get Help

- **Issues**: Open a GitHub issue
- **Questions**: Check [README.md](README.md) FAQ section
- **Contributions**: See [CONTRIBUTING.md](CONTRIBUTING.md)
- **Drift Detection**: See [Production Drift Handling](../guides/PRODUCTION_DRIFT_HANDLING.md)

---

**Ready to evaluate!** 🎉

Start with:
```bash
# Full test suite (including drift tests)
make test
pytest tests/test_drift_detection.py -v

# Drift detection demo
python examples/drift_detection_demo.py
```

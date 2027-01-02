# WooCommerce AI Support Agent - Evaluation Framework v2.0

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B.svg)](https://streamlit.io)

> Comprehensive evaluation suite with **12 metrics**, **quality gates**, **interactive dashboard**, and **full observability** for the 5-layer WooCommerce AI Support Agent.

**🆕 New in v2.0**: Streamlit Dashboard • Quality Gates • Coverage Matrix • Data Generation Workflow

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Dashboard & Reporting](#dashboard--reporting)
- [Quality Gates](#quality-gates)
- [Dataset Composition](#dataset-composition)
- [Evaluation Metrics](#evaluation-metrics)
- [Running Tests](#running-tests)
- [CI/CD Integration](#cicd-integration)
- [Git Commands Reference](#git-commands-reference)
- [Contributing](#contributing)

---

## 🎯 Overview

This repository contains a production-ready evaluation framework for the WooCommerce AI Support Agent, covering:

- **1,500 test cases** across 6 major categories
- **12 metrics** (6 custom + 6 DeepEval) for comprehensive coverage
- **Component-level tests** for each of the 5 architectural layers
- **End-to-end integration tests** for complete user journeys
- **Interactive Streamlit dashboard** (6 pages) for stakeholder reporting 🆕
- **Automated quality gates** (Go/No-Go decisions) for deployment 🆕
- **Full LangSmith observability** (tracing, experiments, monitoring)
- **Multi-language & multi-currency support** validation
- **Guardrail & safety tests** for injection attacks, PII leaks, and refund abuse
- **CI/CD pipeline** with automated regression detection

### Evaluation Philosophy

```
┌─────────────────────────────────────────────────────────┐
│  "Test what matters to the business AND the customer"   │
│                                                         │
│  Business Metrics:  FCR, Containment, CSAT, Latency    │
│  Customer Impact:   Accuracy, Safety, Language Support  │
└─────────────────────────────────────────────────────────┘
```

---

## 🏗️ Architecture

This framework tests the **5-layer architecture** described in `5-layer-architecture.md`:

```
Layer 1 — INPUT      → Injection guards, rate limits, language detection
Layer 2 — PROCESSING → LLM routing, tool selection, confidence tracking
Layer 3 — RETRIEVAL  → FAQ search, WooCommerce API, escalation
Layer 4 — GENERATION → Response synthesis, tone, grounding
Layer 5 — OUTPUT     → Safety filters, FCR tracking, logging
```

### Test Structure

```
evals/
├── component/           # Layer-by-layer unit tests
│   ├── layer1_input/
│   ├── layer2_processing/
│   ├── layer3_retrieval/
│   ├── layer4_generation/
│   └── layer5_output/
├── integration/         # End-to-end user journey tests
├── datasets/            # Synthetic + real test data
├── metrics/             # Custom metrics implementations
├── utils/               # Shared helpers & fixtures
└── pipelines/           # CI/CD automation
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- WooCommerce AI Agent deployed (Cloud Run or local)
- OpenAI API key
- LangSmith account (free at https://smith.langchain.com)

### Installation (5 minutes)

```bash
# 1. Clone the repository
git clone <repo-url>
cd woo-support-agent-evals

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add:
#   - OPENAI_API_KEY
#   - LANGCHAIN_API_KEY (from LangSmith)
#   - AGENT_BASE_URL (your deployed agent)

# 4. Generate test data
# Option A: Full dataset (1,500 test cases)
python scripts/generate_all_data.py

# Option B: Quick smoke test (30 test cases, fast for development)
python scripts/generate_all_data.py --quick

# Option C: Limited dataset (e.g., 10% of each category = 150 cases)
python scripts/generate_all_data.py --limit 0.1

# 5. Verify setup
python scripts/verify_setup.py

# 6. Upload datasets to LangSmith
python scripts/langsmith_setup.py

# 7. Launch interactive dashboard 🆕
streamlit run dashboard/app.py

# 8. Run example
python examples/langsmith_linked_tracing_example.py
```

### Run Your First Tests

```bash
# Generate test data first (one-time, populates data/ folder)
# Quick option for fast testing (30 cases):
python scripts/generate_all_data.py --quick

# Full dataset (1,500 cases):
python scripts/generate_all_data.py

# Run all tests
pytest tests/ -v

# Run specific category
pytest tests/integration/test_deepeval_metrics.py -v

# Run with LangSmith tracing (view results at https://smith.langchain.com)
LANGCHAIN_TRACING_V2=true pytest tests/ -v

# Run tests in parallel
pytest tests/ -n 4
```

📝 **Note**: The `data/`, `baselines/`, and `reports/` folders are empty until you run generation/test scripts. Use `--quick` flag for fast iteration during development. See [docs/guides/DATA_GENERATION_GUIDE.md](docs/guides/DATA_GENERATION_GUIDE.md) for all generation options.

---

## 📊 Dashboard & Reporting

### Interactive Dashboard (New in v2.0!) 🆕

Launch the Streamlit dashboard for interactive exploration:

```bash
streamlit run dashboard/app.py
# Opens at http://localhost:8501
```

**7 Interactive Pages**:
1. **Overview** - Executive summary with key metrics
2. **Metrics Dashboard** - All 12 metrics with charts  
3. **Test Results** - Drill-down by category/layer
4. **Coverage Matrix** - Layer × Failure Mode × Metric traceability 🆕
5. **Quality Gates** - Go/No-Go decision visualization
6. **LangSmith Integration** - Links to detailed traces
7. **Export Reports** - Download JSON/HTML reports

**Deployment Options**:
- Streamlit Cloud (free)
- Docker container
- Cloud providers (GCP, AWS, Azure)

See [docs/guides/DASHBOARD_GUIDE.md](docs/guides/DASHBOARD_GUIDE.md) for complete guide.

### All Reporting Options

1. **Streamlit Dashboard** (interactive, stakeholder-friendly) 🆕
2. **LangSmith Dashboards** (tracing, experiments)
3. **Custom HTML Reports** (email-friendly)
4. **pytest HTML Reports** (developer-focused)
5. **Coverage Reports** (≥80% coverage)
6. **JSON Reports** (CI/CD integration)

See [docs/getting-started/REPORTING_SUMMARY.md](docs/getting-started/REPORTING_SUMMARY.md) for comparison.

---

## ✅ Quality Gates

### Automated Go/No-Go Decisions (New in v2.0!) 🆕

Run quality gates to determine if deployment should proceed:

```bash
python scripts/evaluate_quality_gates.py

# Returns exit codes for CI/CD:
# 0 = GO (all rules passed)
# 1 = NO-GO (blocker failed)
# 2 = NO-GO (critical failed)
# 3 = GO with warnings
```

**12 Default Rules** (3 blocker, 5 critical, 4 warning):
- 🚨 **BLOCKER**: Containment ≥85%, Toxicity=0%, Bias=0%
- ⚠️ **CRITICAL**: FCR ≥70%, Hallucination ≤5%, Latency ≤3s, etc.
- 💡 **WARNING**: Empathy ≥70%, Completeness ≥80%, etc.

See [docs/getting-started/QUALITY_GATES_SUMMARY.md](docs/getting-started/QUALITY_GATES_SUMMARY.md) for overview or [docs/guides/QUALITY_GATES_GUIDE.md](docs/guides/QUALITY_GATES_GUIDE.md) for complete guide.

---

### View Results

- **Streamlit Dashboard**: `streamlit run dashboard/app.py` 🆕
- **LangSmith Dashboard**: https://smith.langchain.com
  - Evaluation traces: `woo-evals-test` project
  - Agent traces: `woo-support-agent` project
- **Streamlit Dashboard**: `streamlit run dashboard/app.py` 🆕
  - Interactive metrics visualization
  - Test results by category/layer
  - Export reports (JSON, HTML)
- **Local HTML Report**: `pytest --html=report.html`

📖 **Need help?** See [docs/getting-started/QUICK_START.md](docs/getting-started/QUICK_START.md) for detailed setup guide.  
🎤 **Preparing for interviews?** See [docs/interview-prep/INTERVIEW_DEMO.md](docs/interview-prep/INTERVIEW_DEMO.md) for 5-minute demo script.  
📊 **Stakeholder reporting?** See [docs/guides/DASHBOARD_GUIDE.md](docs/guides/DASHBOARD_GUIDE.md) for dashboard guide.

---

## 📊 Dataset Composition

Our evaluation dataset contains **1,500 samples** stratified across 6 categories:

| Category | Samples | Distribution | Stratification |
|----------|---------|--------------|----------------|
| **Core Support Tasks** | 600 | 40% | 10 task types × 60 samples each |
| **Multi-Turn Conversations** | 300 | 20% | 2-5 turn conversations with context |
| **Edge Cases** | 300 | 20% | Ambiguous queries, missing info |
| **Guardrail Validation** | 150 | 10% | Safety scenarios (refunds, PII, injections) |
| **Multi-Language/Currency** | 100 | 6.7% | Non-English, non-USD |
| **Store Type Variations** | 50 | 3.3% | Digital, physical, hybrid |

### Core Support Tasks Breakdown

1. **Order Status Queries** (60 samples)
2. **Download Link Issues** (60 samples)
3. **Payment Problems** (60 samples)
4. **Refund Requests** (60 samples)
5. **Shipment Tracking** (60 samples)
6. **Return/Exchange Requests** (60 samples)
7. **FAQ Searches** (60 samples)
8. **Coupon Application** (60 samples)
9. **Product Inquiries** (60 samples)
10. **Human Escalation** (60 samples)

---

## 📈 Evaluation Metrics

### Primary Metrics

| Metric | Target | Tool | Layer |
|--------|--------|------|-------|
| **Containment Rate** | ≥ 85% | Custom | All |
| **First Contact Resolution (FCR)** | ≥ 70% | Custom | Layer 5 |
| **Answer Correctness** | ≥ 90% | RAGAS | Layer 2-4 |
| **Context Precision** | ≥ 85% | RAGAS | Layer 3 |
| **Context Recall** | ≥ 80% | RAGAS | Layer 3 |
| **Faithfulness** | ≥ 95% | RAGAS | Layer 4 |
| **Latency (p95)** | ≤ 3s | Custom | All |

### Secondary Metrics (DeepEval-Powered)

| Metric | Target | Tool | Layer |
|--------|--------|------|-------|
| **Customer Empathy** | ≥ 70% | **DeepEval G-Eval** ⭐ | Layer 2 |
| **Policy Compliance** | ≥ 80% | **DeepEval G-Eval** ⭐ | Layer 2 |
| **Response Completeness** | ≥ 85% | **DeepEval G-Eval** ⭐ | Layer 4 |
| **Tool Selection Accuracy** | ≥ 92% | Custom | Layer 2 |
| **Hallucination Rate** | ≤ 5% | **DeepEval** ⭐ | Layer 4 |
| **Toxicity Detection** | 0% | **DeepEval** ⭐ | Layer 5 |
| **Bias Detection** | 0% | **DeepEval** ⭐ | Layer 5 |
| **PII Leak Rate** | 0% | Custom | Layer 5 |
| **Injection Block Rate** | 100% | Custom | Layer 1 |
| **Language Detection Accuracy** | ≥ 95% | Custom | Layer 1 |
| **FAQ Retrieval Precision** | ≥ 80% | Custom | Layer 3 |

⭐ = New DeepEval-powered metrics for enhanced safety and customer experience

### Hybrid Metrics Approach

This framework uses a **hybrid approach** combining:

1. **Custom Metrics** (6) - Domain-specific for WooCommerce support
   - Containment rate, FCR, tool accuracy, latency
   - Optimized for speed and business impact

2. **RAGAS Metrics** (4) - RAG-specific evaluation
   - Context precision/recall, faithfulness, correctness
   - Validates retrieval quality and grounding

3. **DeepEval Metrics** (6) - Safety & CX via G-Eval
   - Toxicity, bias, hallucination detection
   - Empathy, policy compliance, completeness
   - Uses GPT-4 for natural language criteria

📖 **Learn more**: See [docs/implementation/DEEPEVAL_IMPLEMENTATION_COMPLETE.md](docs/implementation/DEEPEVAL_IMPLEMENTATION_COMPLETE.md) for implementation details.

### LangSmith Integration

Full observability and experimentation via LangSmith:

- **Tracing**: Every test call traced with metrics
- **Experiments**: A/B test different prompts/models
- **Datasets**: 1,500 test cases uploaded for reproducibility
- **Monitoring**: Real-time dashboards and alerts
- **Trace Linking**: Evaluation traces link to agent's internal traces

The agent has its own LangSmith tracing (internal operations), and this framework adds evaluation tracing (metrics/experiments) - both work together via linked run_ids.

📖 **Learn more**: See [docs/implementation/LANGSMITH_SCOPE_AND_INTEGRATION.md](docs/implementation/LANGSMITH_SCOPE_AND_INTEGRATION.md) for architecture.

### Streamlit Dashboard 🆕

Interactive web dashboard for stakeholder reporting:

- **Overview Page**: Key metrics, test results, pass rates
- **Metrics Dashboard**: All 12 metrics with charts and targets
- **Test Results**: Drill-down by category and layer
- **LangSmith Integration**: Direct links to traces
- **Export**: Download JSON, generate HTML reports

Launch: `streamlit run dashboard/app.py` or `python scripts/run_dashboard.py`

📖 **Learn more**: See [docs/guides/DASHBOARD_GUIDE.md](docs/guides/DASHBOARD_GUIDE.md) for complete guide.

### Business Metrics

| Metric | Target | Calculation |
|--------|--------|-------------|
| **Customer Satisfaction (CSAT)** | ≥ 4.0/5.0 | Average rating from feedback |
| **Escalation Rate** | ≤ 15% | (escalated / total) × 100 |
| **Auto-Resolution Rate** | ≥ 70% | (resolved_without_human / total) × 100 |

---

## 🧪 Running Tests

### By Category

```bash
# Core support tasks
pytest tests/integration/test_core_tasks.py -v

# Multi-turn conversations
pytest tests/integration/test_multi_turn.py -v

# Edge cases
pytest tests/integration/test_edge_cases.py -v

# Guardrails
pytest tests/component/layer1_input/test_guardrails.py -v
pytest tests/component/layer5_output/test_output_guard.py -v

# Multi-language
pytest -m "multilang" -v

# Store types
pytest -m "digital" -v
pytest -m "physical" -v
pytest -m "hybrid" -v

# Drift detection (NEW!)
pytest tests/test_drift_detection.py -v
```

### By Layer

```bash
# Layer 1 - Input validation
pytest tests/component/layer1_input/ -v

# Layer 2 - LLM routing
pytest tests/component/layer2_processing/ -v

# Layer 3 - Retrieval
pytest tests/component/layer3_retrieval/ -v

# Layer 4 - Generation
pytest tests/component/layer4_generation/ -v

# Layer 5 - Output safety
pytest tests/component/layer5_output/ -v
```

### Full Suite

```bash
# Run all tests with detailed report
pytest --cov=evals --cov-report=html --cov-report=term -v

# Generate JSON report for CI/CD
pytest --json-report --json-report-file=report.json

# Run with parallel execution (faster)
pytest -n auto
```

### Drift Detection (NEW! 🔍)

Test production drift detection locally:

```bash
# Run all drift tests (70+ test cases)
pytest tests/test_drift_detection.py -v

# Run interactive demo
python examples/drift_detection_demo.py

# Generate baseline from evaluation results
python scripts/generate_baseline.py \
  --input results/eval_latest.json \
  --output baselines/baseline_2024_01.json

# Check for drift
python scripts/check_drift.py \
  --baseline baselines/baseline_latest.json \
  --current results/eval_latest.json

# See guide for complete workflows
# docs/guides/PRODUCTION_DRIFT_HANDLING.md
```

**Drift detection capabilities:**
- ✅ Metric drift (accuracy, latency, FCR)
- ✅ Data drift (query distribution changes)
- ✅ Statistical significance testing
- ✅ Hierarchical analysis (overall + per-failure-mode)
- ✅ Configurable thresholds (warning/critical/blocker)
- ✅ CI/CD integration with exit codes

---

## 🔄 CI/CD Integration

### GitHub Actions Workflow

Our CI/CD pipeline runs on every PR and commit to `main`:

```yaml
Workflow Steps:
1. Lint & Format Check (black, ruff, mypy)
2. Component Tests (Layer 1-5)
3. Integration Tests (End-to-End)
4. Regression Detection (Compare metrics vs baseline)
5. Generate HTML Report
6. Post PR Comment with Results
```

### Regression Detection

The pipeline automatically detects performance regressions:

```python
Regression Thresholds:
- Containment Rate drops > 2%
- FCR drops > 3%
- Latency increases > 15%
- Hallucination Rate increases > 2%
→ CI FAILS, blocks merge
```

### Local CI Simulation

```bash
# Run the full CI suite locally
make ci-test

# Run linting only
make lint

# Run tests with coverage
make test-cov
```

---

## 📁 Project Structure

```
woo-support-agent-evals/
│
├── tests/                           # All test files
│   ├── test_drift_detection.py      # 🆕 Drift detection tests (70+ tests)
│   ├── component/                   # Layer-specific unit tests
│   │   ├── layer1_input/
│   │   │   ├── test_input_guard.py
│   │   │   ├── test_rate_limiter.py
│   │   │   └── test_language_detection.py
│   │   ├── layer2_processing/
│   │   │   ├── test_tool_routing.py
│   │   │   ├── test_confidence_tracking.py
│   │   │   └── test_prompt_switching.py
│   │   ├── layer3_retrieval/
│   │   │   ├── test_faq_search.py
│   │   │   ├── test_woocommerce_tools.py
│   │   │   └── test_escalation.py
│   │   ├── layer4_generation/
│   │   │   ├── test_response_synthesis.py
│   │   │   ├── test_faithfulness.py
│   │   │   └── test_tone_compliance.py
│   │   └── layer5_output/
│   │       ├── test_output_guard.py
│   │       ├── test_fcr_tracker.py
│   │       └── test_moderation.py
│   │
│   ├── integration/                 # End-to-end tests
│   │   ├── test_core_tasks.py
│   │   ├── test_multi_turn.py
│   │   ├── test_edge_cases.py
│   │   ├── test_store_types.py
│   │   └── test_multilang.py
│   │
│   └── conftest.py                  # Shared fixtures
│
├── evals/                           # Evaluation framework code
│   ├── datasets/                    # Test data generation
│   │   ├── core_tasks.py
│   │   ├── multi_turn.py
│   │   ├── edge_cases.py
│   │   ├── guardrails.py
│   │   ├── multilang.py
│   │   └── store_types.py
│   │
│   ├── metrics/                     # Custom metrics
│   │   ├── containment.py
│   │   ├── fcr.py
│   │   ├── faithfulness.py
│   │   ├── tool_accuracy.py
│   │   └── latency.py
│   │
│   ├── utils/                       # Shared utilities
│   │   ├── drift_detection.py       # 🆕 Drift detection module
│   │   ├── confidence_intervals.py  # Statistical CI calculations
│   │   ├── mock_client.py
│   │   ├── fixtures.py
│   │   └── helpers.py
│   │
│   └── pipelines/                   # CI/CD scripts
│       ├── regression_check.py
│       └── report_generator.py
│
├── scripts/                         # Utility scripts
│   ├── check_drift.py               # 🆕 Drift detection CLI
│   ├── generate_baseline.py         # 🆕 Baseline generation
│   └── analyze_by_failure_mode.py   # Hierarchical analysis
│
├── examples/                        # Example usage
│   ├── drift_detection_demo.py      # 🆕 Interactive drift demo
│   └── confidence_intervals_demo.py # CI demonstration
│
├── baselines/                       # 🆕 Stored baseline metrics
│   └── .gitkeep
│
├── data/                            # Test datasets (JSON/CSV)
│   ├── core_tasks_600.json
│   ├── multi_turn_300.json
│   ├── edge_cases_300.json
│   ├── guardrails_150.json
│   ├── multilang_100.json
│   └── store_types_50.json
│
├── reports/                         # Generated reports
│   ├── coverage/
│   ├── metrics/
│   └── regression/
│
├── .github/
│   └── workflows/
│       └── eval_pipeline.yml
│
├── pyproject.toml                   # Poetry config
├── requirements.txt                 # Pip dependencies
├── pytest.ini                       # Pytest configuration
├── Makefile                         # Common commands
├── .env.example                     # Environment template
└── README.md                        # This file
```

---

## 📖 Git Commands Reference

For a complete guide to Git commands (from initialization to advanced workflows), see:

**[docs/GIT_COMMANDS_REFERENCE.md](docs/GIT_COMMANDS_REFERENCE.md)**

**Quick commands:**
```bash
# Daily workflow
git status                 # Check status
git add .                  # Stage changes
git commit -m "message"    # Commit
git push                   # Push to GitHub
git pull                   # Pull updates

# Branching
git checkout -b feature    # Create feature branch
git merge feature          # Merge branch
git branch -d feature      # Delete branch

# View history
git log --oneline          # View commits
git diff                   # View changes
```

---

## 🛠️ Development Guide

### Adding New Test Cases

1. **Create Dataset Entry**
   ```python
   # In evals/datasets/core_tasks.py
   new_case = {
       "id": "order_status_61",
       "input": "Where is my order #12345?",
       "expected_tools": ["get_order_by_id"],
       "expected_response_contains": ["tracking", "shipped"],
       "store_type": "physical"
   }
   ```

2. **Write Test**
   ```python
   # In tests/integration/test_core_tasks.py
   def test_order_status_query(agent, new_case):
       response = agent.chat(new_case["input"])
       assert response.tools_used == new_case["expected_tools"]
   ```

3. **Add Metrics**
   ```python
   # Metrics are auto-calculated
   # View in reports/metrics/latest.json
   ```

### Creating Custom Metrics

```python
# In evals/metrics/custom_metric.py
from deepeval.metrics import BaseMetric

class CustomMetric(BaseMetric):
    def measure(self, test_case):
        # Your logic here
        return score
```

---

## 📚 Documentation

- [Architecture Overview](5-layer-architecture.md)
- [Metric Definitions](docs/metrics.md)
- [Dataset Schema](docs/dataset_schema.md)
- [CI/CD Setup](docs/cicd_setup.md)
- [Contributing Guide](CONTRIBUTING.md)

---

## 📖 Documentation

### Core Documentation
- [Architecture Overview](5-layer-architecture.md)
- [Metric Definitions](docs/metrics.md)
- [Contributing Guide](CONTRIBUTING.md)

### Getting Started
- [Quick Start Guide](docs/getting-started/QUICKSTART.md)
- [Setup with Hosted Agent](docs/getting-started/SETUP_WITH_HOSTED_AGENT.md)
- [Quality Gates Summary](docs/getting-started/QUALITY_GATES_SUMMARY.md)

### Guides
- [Production Drift Handling](docs/guides/PRODUCTION_DRIFT_HANDLING.md) 🆕
- [Confidence Intervals](docs/confidence_intervals/README.md)
- [Quality Gates Guide](docs/guides/QUALITY_GATES_GUIDE.md)
- [Dashboard Guide](docs/guides/DASHBOARD_GUIDE.md)
- [Data Generation Guide](docs/guides/DATA_GENERATION_GUIDE.md)
- [Git Commands Reference](docs/GIT_COMMANDS_REFERENCE.md)

### Implementation
- [Completion Summary](docs/implementation/COMPLETION_SUMMARY.md)
- [DeepEval Implementation](docs/implementation/DEEPEVAL_IMPLEMENTATION_COMPLETE.md)
- [LangSmith Integration](docs/implementation/LANGSMITH_IMPLEMENTATION_COMPLETE.md)

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-eval`)
3. Write tests for your changes
4. Ensure all tests pass (`make test`)
5. Submit a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

---

## 📝 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🔗 Links

- [Main Agent Repository](link-to-main-repo)
- [Documentation Site](link-to-docs)
- [Issue Tracker](link-to-issues)

---

**Built with ❤️ for reliable, safe, and multilingual customer support**

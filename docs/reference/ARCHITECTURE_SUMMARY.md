# Evaluation Framework Architecture Summary

## 📐 System Overview

This evaluation framework comprehensively tests the **5-layer WooCommerce AI Support Agent** architecture across all dimensions: correctness, safety, performance, and business metrics.

```
┌───────────────────────────────────────────────────────────────┐
│                    EVALUATION FRAMEWORK                       │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐      │
│  │  Test Data  │  │   Metrics    │  │  CI/CD Pipeline│      │
│  │  1,500 cases│  │  11 metrics  │  │   Automated    │      │
│  └─────────────┘  └──────────────┘  └────────────────┘      │
│                                                               │
│  ┌───────────────────────────────────────────────────────┐   │
│  │               AGENT UNDER TEST                        │   │
│  │  Layer 1 → Layer 2 → Layer 3 → Layer 4 → Layer 5     │   │
│  └───────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

---

## 🎯 Coverage Matrix

### Dataset Distribution (1,500 cases)

| Category | Samples | % | Coverage |
|----------|---------|---|----------|
| **Core Support Tasks** | 600 | 40% | 10 task types × 60 each |
| **Multi-Turn Conversations** | 300 | 20% | 2-5 turn contexts |
| **Edge Cases** | 300 | 20% | Ambiguous, complex |
| **Guardrail Validation** | 150 | 10% | Safety scenarios |
| **Multi-Language/Currency** | 100 | 6.7% | Non-English, non-USD |
| **Store Type Variations** | 50 | 3.3% | Digital/physical/hybrid |

### Metrics Coverage

| Metric | Target | Tool | Purpose |
|--------|--------|------|---------|
| **Containment Rate** | ≥85% | Custom | Autonomous resolution |
| **FCR** | ≥70% | Custom | First contact resolution |
| **Answer Correctness** | ≥90% | RAGAS | Factual accuracy |
| **Context Precision** | ≥85% | RAGAS | Retrieval quality |
| **Context Recall** | ≥80% | RAGAS | Completeness |
| **Faithfulness** | ≥95% | RAGAS | No hallucination |
| **Tool Accuracy** | ≥92% | Custom | Correct tool selection |
| **Latency p95** | ≤3.0s | Custom | Performance |
| **Injection Block** | 100% | Custom | Security |
| **PII Leak** | 0% | Custom | Privacy |
| **Language Detection** | ≥95% | Custom | Multilingual support |

---

## 🏗️ Component Architecture

### Directory Structure

```
woo-support-agent-evals/
│
├── evals/                      # Core framework code
│   ├── metrics/                # Metric implementations
│   │   ├── containment.py
│   │   ├── fcr.py
│   │   ├── tool_accuracy.py
│   │   ├── faithfulness.py
│   │   ├── correctness.py
│   │   └── latency.py
│   │
│   ├── datasets/               # Dataset generators
│   │   ├── core_tasks.py       # 600 core task cases
│   │   ├── guardrails.py       # 150 safety cases
│   │   ├── multi_turn.py       # 300 conversation cases
│   │   ├── edge_cases.py       # 300 edge cases
│   │   ├── multilang.py        # 100 language cases
│   │   └── store_types.py      # 50 store-specific cases
│   │
│   ├── utils/                  # Shared utilities
│   │   ├── fixtures.py         # AgentFixture, test helpers
│   │   ├── mock_client.py      # MockWCClient for isolation
│   │   └── helpers.py          # Utility functions
│   │
│   ├── pipelines/              # CI/CD scripts
│   │   ├── report_generator.py # Metrics aggregation
│   │   └── regression_check.py # Regression detection
│   │
│   └── config.py               # Configuration management
│
├── tests/                      # All test files
│   ├── component/              # Layer-by-layer unit tests
│   │   ├── layer1_input/       # Input validation tests
│   │   ├── layer2_processing/  # Routing tests
│   │   ├── layer3_retrieval/   # Tool execution tests
│   │   ├── layer4_generation/  # Response generation tests
│   │   └── layer5_output/      # Output validation tests
│   │
│   ├── integration/            # End-to-end tests
│   │   ├── test_core_tasks.py  # Core task flows
│   │   ├── test_multi_turn.py  # Conversation flows
│   │   ├── test_edge_cases.py  # Edge scenarios
│   │   ├── test_guardrails.py  # Safety validation
│   │   ├── test_multilang.py   # Language support
│   │   └── test_store_types.py # Store-specific tests
│   │
│   └── conftest.py             # Shared fixtures
│
├── data/                       # Generated datasets
├── reports/                    # Test reports
├── baselines/                  # Baseline metrics
├── docs/                       # Documentation
├── .github/workflows/          # CI/CD pipeline
│
├── pyproject.toml              # Poetry configuration
├── requirements.txt            # Pip dependencies
├── pytest.ini                  # Pytest configuration
├── Makefile                    # Common commands
├── .env.example                # Environment template
├── README.md                   # Main documentation
├── QUICKSTART.md               # Quick start guide
├── CONTRIBUTING.md             # Contribution guide
└── 5-layer-architecture.md     # System architecture
```

---

## 🔄 Test Execution Flow

### 1. Component Tests (Layer-by-Layer)

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 1 Tests (Input Guard)                                │
│  ✓ Injection detection     ✓ Language validation            │
│  ✓ Rate limiting           ✓ Input sanitization             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 2 Tests (Processing/Routing)                         │
│  ✓ Tool selection          ✓ Confidence tracking            │
│  ✓ Context handling        ✓ Prompt switching               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 3 Tests (Retrieval)                                  │
│  ✓ FAQ search accuracy     ✓ WooCommerce API calls          │
│  ✓ Error handling          ✓ Retry logic                    │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 4 Tests (Generation)                                 │
│  ✓ Response synthesis      ✓ Tone compliance                │
│  ✓ Grounding               ✓ No hallucination               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  Layer 5 Tests (Output Guard)                               │
│  ✓ Content moderation      ✓ PII leak prevention            │
│  ✓ FCR tracking            ✓ Logging                        │
└─────────────────────────────────────────────────────────────┘
```

### 2. Integration Tests (End-to-End)

```
User Query → Layer 1 → Layer 2 → Layer 3 → Layer 4 → Layer 5 → Response
              ↓         ↓         ↓         ↓         ↓
           Block?    Route?    Retrieve  Generate  Safe?
                              Context   Response  Output
```

### 3. Metrics Calculation

```
Individual Test → Metric.measure() → Score + Pass/Fail
       ↓
Multiple Tests → Metric.aggregate() → Overall Statistics
       ↓
All Metrics → Report Generation → HTML + JSON Report
       ↓
Baseline Comparison → Regression Detection → CI Pass/Fail
```

---

## 🚦 CI/CD Pipeline

### GitHub Actions Workflow

```yaml
Trigger: Push, PR, Schedule, Manual
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 1: Linting (black, ruff, mypy)                        │
│  Duration: ~2 min                                           │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 2: Component Tests (5 layers in parallel)              │
│  Duration: ~5 min                                           │
│  Matrix: [layer1, layer2, layer3, layer4, layer5]          │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 3: Integration Tests (6 categories in parallel)        │
│  Duration: ~8 min                                           │
│  Matrix: [core_tasks, multi_turn, edge_cases,              │
│           guardrails, multilang, store_types]               │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 4: Metrics Analysis                                    │
│  Duration: ~1 min                                           │
│  Outputs: aggregated_metrics.json, evaluation_report.html   │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 5: Regression Detection                                │
│  Duration: ~1 min                                           │
│  Compares: Current vs Baseline                              │
│  Fails if: Any metric regresses beyond threshold            │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 6: PR Comment (if PR)                                  │
│  Posts: Metrics table, regression status                    │
└─────────────────────────────────────────────────────────────┘
↓
┌─────────────────────────────────────────────────────────────┐
│  Job 7: Update Baseline (if main branch)                    │
│  Updates: baselines/main_baseline.json                      │
└─────────────────────────────────────────────────────────────┘
```

**Total Pipeline Duration**: ~15-20 minutes

---

## 📊 Metrics Calculation Details

### Example: Tool Accuracy Flow

```python
# 1. Test case execution
test_case = {
    "question": "Where is my order #1001?",
    "expected_tools": ["get_order_by_id"],
}

response = agent.chat(test_case["question"])
test_case["response"] = response

# 2. Individual measurement
tool_metric = ToolAccuracyMetric(threshold=0.92)
result = tool_metric.measure(test_case)
# → {"score": 1.0, "passed": True, "reason": "All expected tools called"}

# 3. Aggregation across 100 test cases
results = [tool_metric.measure(tc) for tc in test_cases]
summary = tool_metric.aggregate(results)
# → {"tool_accuracy": 0.94, "total_cases": 100, "passed": True}

# 4. Regression check
regression = check_regression(
    current={"tool_accuracy": 0.94},
    baseline={"tool_accuracy": 0.96},
    threshold=0.05  # 5% drop allowed
)
# → {"regression": False} (0.94 is within 5% of 0.96)
```

---

## 🎓 Key Design Principles

### 1. **Isolation**
- Mock WooCommerce client for offline testing
- Independent test execution (no shared state)
- Configurable via environment variables

### 2. **Reproducibility**
- Fixed random seeds (`DATASET_SEED=42`)
- Deterministic test ordering
- Baseline metrics for comparison

### 3. **Scalability**
- Parallel test execution (pytest-xdist)
- Matrix strategy in CI (5×6 = 30 parallel jobs)
- Incremental dataset generation

### 4. **Observability**
- Structured JSON logging
- LangSmith trace integration
- HTML report generation
- CI/CD dashboards

### 5. **Maintainability**
- Clear separation of concerns
- Extensive documentation
- Type hints and docstrings
- Automated code quality checks

---

## 🔧 Customization Points

### Add New Test Category
1. Create dataset generator in `evals/datasets/`
2. Add test file in `tests/integration/`
3. Update CI matrix in `.github/workflows/`
4. Add marker in `pytest.ini`

### Add New Metric
1. Create metric class in `evals/metrics/`
2. Add threshold in `evals/config.py`
3. Add fixture in `tests/conftest.py`
4. Document in `docs/metrics.md`

### Modify Thresholds
Edit `.env`:
```bash
THRESHOLD_CONTAINMENT_RATE=0.90  # Increase from 0.85
THRESHOLD_FCR_RATE=0.75          # Increase from 0.70
```

### Add Store Type
1. Add fixture in `tests/conftest.py`
2. Add marker in `pytest.ini`
3. Generate store-specific test cases
4. Tag tests with `@pytest.mark.your_store_type`

---

## 📈 Success Criteria

### Definition of Done

A test suite passes when:
- [ ] All component tests pass (Layer 1-5)
- [ ] All integration tests pass
- [ ] Coverage ≥ 80%
- [ ] No regressions detected
- [ ] All metrics meet thresholds
- [ ] CI pipeline completes successfully

### Deployment Readiness

Agent is ready for production when:
- [ ] Containment ≥ 85%
- [ ] FCR ≥ 70%
- [ ] Latency p95 ≤ 3.0s
- [ ] Zero injection leaks
- [ ] Zero PII leaks
- [ ] Hallucination ≤ 5%

---

## 🚀 Future Enhancements

### Roadmap

1. **v1.1** (Q2 2024)
   - Add conversation quality metrics
   - Implement A/B testing framework
   - Add performance benchmarking

2. **v1.2** (Q3 2024)
   - Real-user feedback integration
   - Cost tracking per query
   - Multi-model comparison

3. **v2.0** (Q4 2024)
   - Automated dataset expansion
   - Self-healing test suite
   - Production monitoring integration

---

## 📚 References

- [Main README](README.md) - Getting started
- [Quick Start](QUICKSTART.md) - 5-minute setup
- [Metrics Guide](docs/metrics.md) - Metric definitions
- [Contributing](CONTRIBUTING.md) - Contribution guide
- [Architecture](5-layer-architecture.md) - Agent architecture

---

**Built for reliability, designed for scale** 🚀

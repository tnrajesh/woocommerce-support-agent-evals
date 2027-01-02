# Project Structure

Complete directory and file structure of the WooCommerce AI Support Agent Evaluation Framework.

```
woo-support-agent-evals/
│
├── 📄 README.md                          # Main documentation
├── 📄 QUICKSTART.md                      # 5-minute setup guide
├── 📄 CONTRIBUTING.md                    # Contribution guidelines
├── 📄 ARCHITECTURE_SUMMARY.md            # Architecture overview
├── 📄 PROJECT_STRUCTURE.md               # This file
├── 📄 5-layer-architecture.md            # Agent architecture (reference)
│
├── 📄 .env.example                       # Environment variables template
├── 📄 .gitignore                         # Git ignore rules
├── 📄 pyproject.toml                     # Poetry configuration
├── 📄 requirements.txt                   # Pip dependencies
├── 📄 pytest.ini                         # Pytest configuration
├── 📄 Makefile                           # Common commands
│
├── 📁 .github/
│   └── workflows/
│       └── 📄 eval_pipeline.yml          # CI/CD pipeline (GitHub Actions)
│
├── 📁 evals/                             # Core evaluation framework
│   ├── 📄 __init__.py
│   ├── 📄 config.py                      # Configuration management
│   │
│   ├── 📁 metrics/                       # Metric implementations
│   │   ├── 📄 __init__.py
│   │   ├── 📄 containment.py             # Containment rate metric
│   │   ├── 📄 fcr.py                     # First Contact Resolution
│   │   ├── 📄 tool_accuracy.py           # Tool selection accuracy
│   │   ├── 📄 faithfulness.py            # Hallucination detection (RAGAS)
│   │   ├── 📄 correctness.py             # Answer correctness (RAGAS)
│   │   └── 📄 latency.py                 # Response time metrics
│   │
│   ├── 📁 datasets/                      # Dataset generators
│   │   ├── 📄 __init__.py
│   │   ├── 📄 core_tasks.py              # 600 core task test cases
│   │   ├── 📄 guardrails.py              # 150 safety test cases
│   │   ├── 📄 multi_turn.py              # 300 conversation flows (TBD)
│   │   ├── 📄 edge_cases.py              # 300 edge scenarios (TBD)
│   │   ├── 📄 multilang.py               # 100 language tests (TBD)
│   │   └── 📄 store_types.py             # 50 store-specific tests (TBD)
│   │
│   ├── 📁 utils/                         # Shared utilities
│   │   ├── 📄 __init__.py
│   │   ├── 📄 fixtures.py                # AgentFixture, test helpers
│   │   ├── 📄 mock_client.py             # MockWCClient (synthetic data)
│   │   └── 📄 helpers.py                 # Utility functions
│   │
│   └── 📁 pipelines/                     # CI/CD automation
│       ├── 📄 __init__.py
│       ├── 📄 report_generator.py        # Metrics aggregation & HTML reports
│       └── 📄 regression_check.py        # Regression detection
│
├── 📁 tests/                             # Test suite
│   ├── 📄 __init__.py
│   ├── 📄 conftest.py                    # Shared fixtures & pytest config
│   │
│   ├── 📁 component/                     # Unit tests (layer-by-layer)
│   │   ├── 📄 __init__.py
│   │   │
│   │   ├── 📁 layer1_input/              # Layer 1: Input validation
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 test_input_guard.py    # ✓ Injection, language, sanitization
│   │   │   ├── 📄 test_rate_limiter.py   # Rate limiting tests (TBD)
│   │   │   └── 📄 test_language_detection.py  # Language detection (TBD)
│   │   │
│   │   ├── 📁 layer2_processing/         # Layer 2: LLM routing
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 test_tool_routing.py   # Tool selection tests (TBD)
│   │   │   ├── 📄 test_confidence_tracking.py  # Confidence counter (TBD)
│   │   │   └── 📄 test_prompt_switching.py     # Store-type prompts (TBD)
│   │   │
│   │   ├── 📁 layer3_retrieval/          # Layer 3: Retrieval & tools
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 test_faq_search.py     # Pinecone FAQ search (TBD)
│   │   │   ├── 📄 test_woocommerce_tools.py   # WC API tools (TBD)
│   │   │   └── 📄 test_escalation.py     # Human escalation (TBD)
│   │   │
│   │   ├── 📁 layer4_generation/         # Layer 4: Response generation
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 test_response_synthesis.py  # Generation tests (TBD)
│   │   │   ├── 📄 test_faithfulness.py   # Grounding tests (TBD)
│   │   │   └── 📄 test_tone_compliance.py     # Tone rules (TBD)
│   │   │
│   │   └── 📁 layer5_output/             # Layer 5: Output validation
│   │       ├── 📄 __init__.py
│   │       ├── 📄 test_output_guard.py   # Safety filters (TBD)
│   │       ├── 📄 test_fcr_tracker.py    # FCR tracking (TBD)
│   │       └── 📄 test_moderation.py     # Content moderation (TBD)
│   │
│   └── 📁 integration/                   # End-to-end tests
│       ├── 📄 __init__.py
│       ├── 📄 test_core_tasks.py         # ✓ Core support tasks
│       ├── 📄 test_multi_turn.py         # Multi-turn conversations (TBD)
│       ├── 📄 test_edge_cases.py         # Edge scenarios (TBD)
│       ├── 📄 test_guardrails.py         # Safety validation (TBD)
│       ├── 📄 test_multilang.py          # Language support (TBD)
│       └── 📄 test_store_types.py        # Store-specific tests (TBD)
│
├── 📁 data/                              # Generated test datasets
│   ├── 📄 core_tasks_600.json            # Generated by core_tasks.py
│   ├── 📄 guardrails_150.json            # Generated by guardrails.py
│   ├── 📄 multi_turn_300.json            # (TBD)
│   ├── 📄 edge_cases_300.json            # (TBD)
│   ├── 📄 multilang_100.json             # (TBD)
│   └── 📄 store_types_50.json            # (TBD)
│
├── 📁 reports/                           # Generated reports
│   ├── 📁 coverage/                      # HTML coverage reports
│   │   └── 📄 index.html
│   ├── 📁 metrics/                       # Metrics JSON files
│   │   └── 📄 latest.json
│   └── 📄 evaluation_report.html         # Aggregated HTML report
│
├── 📁 baselines/                         # Baseline metrics
│   └── 📄 main_baseline.json             # Updated on main branch merges
│
├── 📁 logs/                              # Execution logs
│   └── 📄 eval.log
│
└── 📁 docs/                              # Additional documentation
    ├── 📄 metrics.md                     # ✓ Metric definitions
    ├── 📄 dataset_schema.md              # Dataset format (TBD)
    └── 📄 cicd_setup.md                  # CI/CD details (TBD)
```

---

## 📊 Statistics

### Files Created: **36**
### Lines of Code: **~5,000+**
### Test Coverage Target: **≥80%**

### Breakdown by Component

| Component | Files | Purpose |
|-----------|-------|---------|
| **Metrics** | 6 | Custom evaluation metrics |
| **Datasets** | 2 (+ 4 TBD) | Test case generators |
| **Utils** | 3 | Shared helpers & fixtures |
| **Pipelines** | 2 | CI/CD automation |
| **Component Tests** | 1 (+ 14 TBD) | Layer-specific tests |
| **Integration Tests** | 1 (+ 5 TBD) | End-to-end tests |
| **Documentation** | 7 | Guides & references |
| **Configuration** | 9 | Setup & config files |

---

## 🎯 Test Distribution

### Current Status (✓ = Implemented)

#### Component Tests (Layer-by-Layer)
- **Layer 1 - Input**: ✓ Input guard tests (injection, language, sanitization)
- **Layer 2 - Processing**: ⏳ Tool routing tests (TBD)
- **Layer 3 - Retrieval**: ⏳ FAQ search, WC API tests (TBD)
- **Layer 4 - Generation**: ⏳ Response synthesis tests (TBD)
- **Layer 5 - Output**: ⏳ Output guard tests (TBD)

#### Integration Tests (End-to-End)
- **Core Tasks**: ✓ Order status, downloads, refunds, FAQ, tracking, returns, escalation
- **Multi-Turn**: ⏳ Conversation flows (TBD)
- **Edge Cases**: ⏳ Ambiguous queries (TBD)
- **Guardrails**: ⏳ Safety validation (TBD)
- **Multi-Language**: ⏳ Language support (TBD)
- **Store Types**: ⏳ Store-specific scenarios (TBD)

#### Datasets
- **Core Tasks**: ✓ 600 cases generated
- **Guardrails**: ✓ 150 cases generated
- **Multi-Turn**: ⏳ 300 cases (TBD)
- **Edge Cases**: ⏳ 300 cases (TBD)
- **Multi-Language**: ⏳ 100 cases (TBD)
- **Store Types**: ⏳ 50 cases (TBD)

---

## 🔧 Key Configuration Files

### `.env.example`
Environment variables template with:
- API keys (OpenAI, Pinecone, LangSmith)
- Agent configuration
- Metric thresholds
- CI/CD settings

### `pyproject.toml`
Poetry project configuration with:
- Dependencies (pytest, deepeval, ragas, etc.)
- Test markers
- Coverage settings
- Code quality tools (black, ruff, mypy)

### `pytest.ini`
Pytest configuration with:
- Test discovery patterns
- Markers for categorization
- Coverage requirements (≥80%)
- Timeout settings

### `Makefile`
Common commands:
- `make test` - Run all tests
- `make test-cov` - Run with coverage
- `make lint` - Code quality checks
- `make ci-test` - Full CI simulation

---

## 🚀 Usage Examples

### Run Specific Component
```bash
pytest tests/component/layer1_input/ -v
```

### Run Specific Integration Category
```bash
pytest -m core_task -v
```

### Generate Reports
```bash
make test-cov
# Open reports/coverage/index.html
```

### Generate Datasets
```bash
python -m evals.datasets.core_tasks
python -m evals.datasets.guardrails
```

### Check Regressions
```bash
python evals/pipelines/regression_check.py \
  --current reports/aggregated_metrics.json \
  --baseline baselines/main_baseline.json
```

---

## 📈 Expansion Roadmap

To reach full 1,500 test case coverage:

### Phase 1: Complete Component Tests (Week 1-2)
- [ ] Layer 2-5 component tests
- [ ] ~60-80 additional test functions

### Phase 2: Complete Integration Tests (Week 2-3)
- [ ] Multi-turn conversation tests
- [ ] Edge case tests
- [ ] Guardrail validation tests
- [ ] Multi-language tests
- [ ] Store type tests

### Phase 3: Complete Datasets (Week 3-4)
- [ ] Multi-turn dataset generator (300 cases)
- [ ] Edge cases dataset generator (300 cases)
- [ ] Multi-language dataset generator (100 cases)
- [ ] Store types dataset generator (50 cases)

### Phase 4: Documentation (Week 4)
- [ ] Complete docs/dataset_schema.md
- [ ] Complete docs/cicd_setup.md
- [ ] Add architecture diagrams
- [ ] Add example notebooks

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Adding new test cases
- Creating custom metrics
- Code style guidelines
- PR process

---

## 📚 Documentation Index

| Document | Purpose | Audience |
|----------|---------|----------|
| [README.md](README.md) | Main entry point | Everyone |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup | New users |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guide | Contributors |
| [ARCHITECTURE_SUMMARY.md](ARCHITECTURE_SUMMARY.md) | System overview | Architects |
| [docs/metrics.md](docs/metrics.md) | Metric definitions | Test writers |
| [5-layer-architecture.md](5-layer-architecture.md) | Agent architecture | Developers |

---

**Status**: ✅ Core framework operational, ready for expansion

**Next Steps**: 
1. Run `make test` to validate setup
2. Generate datasets with `make generate-datasets`
3. Review CONTRIBUTING.md to add more test cases

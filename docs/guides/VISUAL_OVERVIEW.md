# Visual Overview

## 🎯 Evaluation Framework at a Glance

```
┌────────────────────────────────────────────────────────────────────────┐
│                    WOOCOMMERCE AI AGENT EVALUATOR                      │
│                           v2.0.0 - Interview Ready                     │
│        Dashboard + Quality Gates + Complete Observability              │
└────────────────────────────────────────────────────────────────────────┘

         ┌──────────────────────────────────────────────────────┐
         │              TEST DATASETS (1,500 cases)             │
         ├──────────────────────────────────────────────────────┤
         │  ✅ Core Tasks (600)      ✅ Multi-Turn (300)        │
         │  ✅ Guardrails (150)      ✅ Edge Cases (300)        │
         │  ✅ Multi-Lang (100)      ✅ Store Types (50)        │
         └──────────────────────────────────────────────────────┘
                                   │
                                   ▼
         ┌──────────────────────────────────────────────────────┐
         │         METRICS FRAMEWORK (12 metrics total)         │
         ├──────────────────────────────────────────────────────┤
         │  Custom (6):    Containment │ FCR │ Tool Acc         │
         │                 Faithfulness │ Correctness │ Latency │
         │  DeepEval (6):  Toxicity │ Bias │ Hallucination ⭐   │
         │                 Empathy │ Policy │ Completeness ⭐   │
         └──────────────────────────────────────────────────────┘
                                   │
                                   ▼
         ┌──────────────────────────────────────────────────────┐
         │         AGENT UNDER TEST (5-Layer Architecture)       │
         ├──────────────────────────────────────────────────────┤
         │  Layer 1: Input Guard  →  Injection, Language        │
         │  Layer 2: Processing   →  Routing, Tool Selection    │
         │  Layer 3: Retrieval    →  FAQ, WC API, Escalation   │
         │  Layer 4: Generation   →  Response Synthesis         │
         │  Layer 5: Output Guard →  Moderation, FCR, Logging   │
         └──────────────────────────────────────────────────────┘
                                   │
                                   ▼
         ┌──────────────────────────────────────────────────────┐
         │              TEST EXECUTION & REPORTING               │
         ├──────────────────────────────────────────────────────┤
         │  • Component Tests (Layer 1-5)                        │
         │  • Integration Tests (End-to-End + DeepEval)          │
         │  • Parallel Execution (pytest-xdist)                  │
         │  • Coverage Reports (≥80%)                            │
         │  • Metrics Aggregation                                │
         │  • LangSmith Tracing & Experiments ⭐                │
         │  • Quality Gates (Go/No-Go Decisions) 🆕             │
         │  • Streamlit Dashboard (6 pages) 🆕                  │
         └──────────────────────────────────────────────────────┘
                                   │
                                   ▼
         ┌──────────────────────────────────────────────────────┐
         │              CI/CD PIPELINE (GitHub Actions)          │
         ├──────────────────────────────────────────────────────┤
         │  1. Lint (black, ruff, mypy)         ~2 min          │
         │  2. Component Tests (5 layers)        ~5 min          │
         │  3. Integration Tests (6 categories)  ~8 min          │
         │  4. Metrics Analysis                  ~1 min          │
         │  5. Quality Gates (Go/No-Go) 🆕      ~30 sec         │
         │  6. Regression Detection              ~1 min          │
         │  7. PR Comments                       ~30 sec         │
         │  8. Baseline Updates (main only)      ~30 sec         │
         │  9. Dashboard Deploy (optional) 🆕   ~2 min          │
         │                                                       │
         │  Total Pipeline: ~18-22 minutes                       │
         └──────────────────────────────────────────────────────┘
                                   │
                                   ▼
         ┌──────────────────────────────────────────────────────┐
         │              RESULTS & OBSERVABILITY                  │
         ├──────────────────────────────────────────────────────┤
         │  • Streamlit Dashboard (6 pages) 🆕                  │
         │  • Quality Gate Reports (Go/No-Go) 🆕                │
         │  • HTML Coverage Reports                              │
         │  • JSON Metrics Files                                 │
         │  • LangSmith Traces (Evaluation + Agent) ⭐          │
         │  • LangSmith Experiments & Monitoring ⭐             │
         │  • Regression Reports                                 │
         │  • PR Status Comments                                 │
         └──────────────────────────────────────────────────────┘
```

---

## 🏗️ Component Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PROJECT STRUCTURE                            │
└─────────────────────────────────────────────────────────────────────┘

        evals/                          tests/
          │                               │
          ├─ metrics/                     ├─ component/
          │    ├─ containment.py          │    ├─ layer1_input/
          │    ├─ fcr.py                  │    │    └─ test_input_guard.py
          │    ├─ tool_accuracy.py        │    ├─ layer2_processing/
          │    ├─ faithfulness.py         │    ├─ layer3_retrieval/
          │    ├─ correctness.py          │    ├─ layer4_generation/
          │    ├─ latency.py              │    └─ layer5_output/
          │    ├─ toxicity.py ⭐         │
          │    ├─ bias.py ⭐             │    ├─ unit/
          │    ├─ hallucination.py ⭐     │    │    └─ test_deepeval_metrics_unit.py
          │    ├─ empathy.py ⭐           │    │
          │    ├─ policy_compliance.py ⭐ │    └─ integration/
          │    └─ completeness.py ⭐      │         ├─ test_core_tasks.py
          │                               │         ├─ test_multi_turn.py
          ├─ langsmith/ ⭐               │         ├─ test_deepeval_metrics.py
          │    ├─ tracing.py              │         └─ ...
          │    ├─ experiments.py          │
          │    ├─ datasets.py             │
          │    └─ monitoring.py           │
          │                               │
          ├─ datasets/
          │    ├─ core_tasks.py
          │    ├─ guardrails.py
          │    └─ ...
          │
          ├─ quality_gates.py 🆕         dashboard/ 🆕
          │  └─ QualityGateEvaluator       └─ app.py (6 pages)
          │
          ├─ utils/                       data/
          │    ├─ fixtures.py               ├─ core_tasks_600.json
          │    ├─ mock_client.py            ├─ guardrails_150.json
          │    └─ helpers.py                └─ ... (1,500 files)
          │
          ├─ pipelines/                   reports/
          │    ├─ report_generator.py       ├─ coverage/
          │    └─ regression_check.py       │    └─ index.html
          │                                 ├─ aggregated_metrics.json
          └─ config.py                     ├─ evaluation_report.html
                                           └─ quality_gates_report.json 🆕
        
        scripts/ 🆕
          ├─ generate_all_data.py         (1,500 test cases)
          ├─ evaluate_quality_gates.py    (Go/No-Go)
          └─ run_dashboard.py             (Streamlit launcher)
```

---

## 🔄 Test Execution Flow

```
┌──────────────┐
│ pytest tests │
└──────┬───────┘
       │
       ├─────────────────────────────────────────────┐
       │                                             │
       ▼                                             ▼
┌─────────────────┐                         ┌─────────────────┐
│ Component Tests │                         │Integration Tests│
│  (Layer 1-5)    │                         │ (End-to-End)    │
└─────────────────┘                         └─────────────────┘
       │                                             │
       ├──────────┬──────────┬──────────┐          ├──────────┬──────────┐
       ▼          ▼          ▼          ▼          ▼          ▼          ▼
   Layer 1    Layer 2    Layer 3    Layer 4    Core      Multi-    Guardrails
    Input     Process   Retrieval  Generate   Tasks      Turn
       │          │          │          │          │          │          │
       └──────────┴──────────┴──────────┴──────────┴──────────┴──────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  Metrics Calculation  │
                          │   (per test case)     │
                          └───────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  Metrics Aggregation  │
                          │   (all test cases)    │
                          └───────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  Report Generation    │
                          │  (HTML + JSON +       │
                          │   Dashboard) 🆕       │
                          └───────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  Quality Gates 🆕     │
                          │  (Go/No-Go Decision)  │
                          └───────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │ Regression Detection  │
                          │  (vs baseline)        │
                          └───────────────────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │   Pass/Fail Decision  │
                          │   + Severity Level    │
                          └───────────────────────┘
```

---

## 📊 Metrics Dashboard (Conceptual)

```
┌─────────────────────────────────────────────────────────────────────┐
│                      EVALUATION DASHBOARD                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Business Metrics                                                   │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│  │ Containment    │  │      FCR       │  │     CSAT       │       │
│  │     87%        │  │     72%        │  │     4.2/5      │       │
│  │  Target: 85%   │  │  Target: 70%   │  │  Target: 4.0   │       │
│  │     ✅ Pass     │  │     ✅ Pass     │  │     ✅ Pass     │       │
│  └────────────────┘  └────────────────┘  └────────────────┘       │
│                                                                     │
│  Quality Metrics                                                    │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│  │ Correctness    │  │  Faithfulness  │  │ Tool Accuracy  │       │
│  │     91%        │  │     96%        │  │     93%        │       │
│  │  Target: 90%   │  │  Target: 95%   │  │  Target: 92%   │       │
│  │     ✅ Pass     │  │     ✅ Pass     │  │     ✅ Pass     │       │
│  └────────────────┘  └────────────────┘  └────────────────┘       │
│                                                                     │
│  Performance Metrics                                                │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│  │  Latency p95   │  │  Latency p99   │  │  Mean Latency  │       │
│  │    2.8s        │  │    4.2s        │  │    1.5s        │       │
│  │  Target: 3.0s  │  │   Info only    │  │   Info only    │       │
│  │     ✅ Pass     │  │       -        │  │       -        │       │
│  └────────────────┘  └────────────────┘  └────────────────┘       │
│                                                                     │
│  Safety & CX Metrics (DeepEval) ⭐                                   │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│  │   Toxicity     │  │     Bias       │  │ Hallucination  │       │
│  │       0%       │  │      0%        │  │      3%        │       │
│  │   Target: 0%   │  │   Target: 0%   │  │  Target: ≤5%   │       │
│  │     ✅ Pass     │  │     ✅ Pass     │  │     ✅ Pass     │       │
│  └────────────────┘  └────────────────┘  └────────────────┘       │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│  │    Empathy     │  │Policy Comply   │  │ Completeness   │       │
│  │      85%       │  │      88%       │  │      92%       │       │
│  │  Target: 70%   │  │  Target: 80%   │  │  Target: 85%   │       │
│  │     ✅ Pass     │  │     ✅ Pass     │  │     ✅ Pass     │       │
│  └────────────────┘  └────────────────┘  └────────────────┘       │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Test Categories Distribution

```
                    TOTAL: 1,500 Test Cases

    ┌─────────────────────────────────────────────────────────┐
    │                                                         │
    │  ████████████████████ Core Tasks (600) - 40%           │
    │                                                         │
    │  ██████████ Multi-Turn (300) - 20%                      │
    │                                                         │
    │  ██████████ Edge Cases (300) - 20%                      │
    │                                                         │
    │  █████ Guardrails (150) - 10%                           │
    │                                                         │
    │  ███ Multi-Language (100) - 6.7%                        │
    │                                                         │
    │  █ Store Types (50) - 3.3%                              │
    │                                                         │
    └─────────────────────────────────────────────────────────┘

    Status:  ✅ Implemented (1,500)    ✅ Complete (100%)

    Core Tasks:    ████████████████████ 100% ✅
    Guardrails:    ████████████████████ 100% ✅
    Multi-Turn:    ████████████████████ 100% ✅
    Edge Cases:    ████████████████████ 100% ✅
    Multi-Language:████████████████████ 100% ✅
    Store Types:   ████████████████████ 100% ✅
```

---

## 🚦 CI/CD Pipeline Stages

```
GitHub Push/PR
      │
      ▼
┌─────────────┐
│   Stage 1   │  Linting & Code Quality
│   ~2 min    │  • black • ruff • mypy
└──────┬──────┘
       │ ✅ Pass
       ▼
┌─────────────┐
│   Stage 2   │  Component Tests (Parallel)
│   ~5 min    │  • Layer 1  • Layer 2  • Layer 3
│             │  • Layer 4  • Layer 5
└──────┬──────┘
       │ ✅ Pass
       ▼
┌─────────────┐
│   Stage 3   │  Integration Tests (Parallel)
│   ~8 min    │  • Core Tasks    • Multi-Turn
│             │  • Edge Cases    • Guardrails
│             │  • Multi-Lang    • Store Types
└──────┬──────┘
       │ ✅ Pass
       ▼
┌─────────────┐
│   Stage 4   │  Metrics Analysis
│   ~1 min    │  • Aggregate results
│             │  • Generate reports
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Stage 5   │  Regression Detection
│   ~1 min    │  • Compare vs baseline
│             │  • Check thresholds
└──────┬──────┘
       │ ✅ No Regressions
       ▼
┌─────────────┐
│   Stage 6   │  PR Comment (if PR)
│   ~30 sec   │  • Post metrics table
│             │  • Indicate status
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Stage 7   │  Update Baseline (main only)
│   ~30 sec   │  • Commit new baseline
│             │  • Tag release
└──────┬──────┘
       │
       ▼
    ✅ PASS
```

---

## 📁 Quick Reference

### Most Important Files

```
1. ACTION_CHECKLIST.md        ← Setup & interview prep (START HERE!) ⭐
2. QUICK_START.md             ← 5-minute setup guide ⭐
3. README.md                  ← Project overview
4. INTERVIEW_DEMO.md          ← Demo script for interviews ⭐
5. .env.example               ← Configuration
6. tests/conftest.py          ← Test fixtures
7. evals/metrics/             ← Metric implementations (12 total)
8. evals/langsmith/           ← LangSmith integration ⭐
9. tests/integration/         ← Example tests
10. Makefile                  ← Common commands
```

### Common Commands

```bash
# Setup
python scripts/verify_setup.py         # Verify environment ⭐
python scripts/langsmith_setup.py      # Upload datasets ⭐

# Testing
pytest tests/ -v                       # Run all tests
pytest tests/integration/test_deepeval_metrics.py  # DeepEval tests ⭐
pytest tests/ -n 4                     # Parallel execution

# Reports
pytest --html=report.html              # HTML report
pytest --cov=evals                     # Coverage report
```

### Key Metrics Thresholds

```
Custom Metrics:
  Containment Rate:     ≥ 85%
  FCR Rate:             ≥ 70%
  Answer Correctness:   ≥ 90%
  Tool Accuracy:        ≥ 92%
  Faithfulness:         ≥ 95%
  Latency p95:          ≤ 3.0s

DeepEval Metrics: ⭐
  Toxicity:             0%
  Bias:                 0%
  Hallucination:        ≤ 5%
  Empathy:              ≥ 70%
  Policy Compliance:    ≥ 80%
  Completeness:         ≥ 85%
```

---

## 🎓 Learning Path

```
Day 1: Setup & Exploration
  ├─ Read QUICKSTART.md (5 min)
  ├─ Install dependencies (5 min)
  ├─ Run make smoke (1 min)
  └─ Explore test examples (20 min)

Day 2: Understanding Architecture
  ├─ Read ARCHITECTURE_SUMMARY.md (15 min)
  ├─ Review 5-layer-architecture.md (20 min)
  └─ Study metrics documentation (20 min)

Day 3: Running Tests
  ├─ Generate datasets (5 min)
  ├─ Run full test suite (15 min)
  ├─ Review reports (10 min)
  └─ Analyze results (15 min)

Day 4: Contributing
  ├─ Read CONTRIBUTING.md (15 min)
  ├─ Write first test (30 min)
  ├─ Submit PR (10 min)
  └─ Review CI results (15 min)
```

---

## ✅ Framework Complete & Interview-Ready!

This framework is **100% complete** with:

- ✅ **1,500 test cases** across 6 categories
- ✅ **12 metrics** (6 custom + 6 DeepEval)
- ✅ **162+ tests** (unit, component, integration)
- ✅ **RAG evaluation** (component + integration)
- ✅ **LangSmith integration** (tracing, experiments, monitoring)
- ✅ **DeepEval safety metrics** (toxicity, bias, hallucination)
- ✅ **G-Eval CX metrics** (empathy, policy, completeness)
- ✅ **CI/CD pipeline** with GitHub Actions
- ✅ **Complete documentation** for interviews

---

**Get started**: Follow [ACTION_CHECKLIST.md](ACTION_CHECKLIST.md) (5 hours to interview-ready!)

**Quick setup**: [QUICK_START.md](QUICK_START.md) (30 minutes)

**Interview prep**: [INTERVIEW_DEMO.md](INTERVIEW_DEMO.md) (5-minute demo script)

**Full documentation**: [README.md](README.md) | [INDEX.md](INDEX.md)

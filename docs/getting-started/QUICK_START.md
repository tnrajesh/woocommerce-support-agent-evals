# Quick Start Guide - LangSmith Integration

## Prerequisites ✅
- Python 3.10+
- WooCommerce agent running (https://designranga-repo-supportagent-1042667465329.us-central1.run.app)
- OpenAI API key

## Setup Steps (5 minutes)

### 1. Sign up for LangSmith
1. Go to https://smith.langchain.com
2. Sign up for free account
3. Copy your API key from Settings

### 2. Configure Environment Variables
```bash
# Copy example to actual .env
cp .env.example .env

# Edit .env and add:
LANGCHAIN_API_KEY=your_key_from_langsmith
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=woo-evals-test

# Also verify:
OPENAI_API_KEY=your_openai_key
AGENT_BASE_URL=https://designranga-repo-supportagent-1042667465329.us-central1.run.app
```

### 3. Install Dependencies
```bash
# If not already installed
pip install -r requirements.txt
```

### 4. Verify Setup
```bash
# Test connection to agent and LangSmith
python scripts/verify_setup.py
```

### 5. Run LangSmith Setup
```bash
# Upload datasets and configure monitoring
python scripts/langsmith_setup.py
```

### 6. Run Example
```bash
# Test linked tracing between agent and evaluation
python examples/langsmith_linked_tracing_example.py
```

## View Results

### LangSmith Dashboard
- **Evaluation traces**: https://smith.langchain.com/o/default/projects/p/woo-evals-test
- **Agent traces**: https://smith.langchain.com/o/default/projects/p/woo-support-agent

### What to Look For
1. **Traces** - See each agent call with metrics
2. **Experiments** - Compare different prompts/configurations
3. **Datasets** - Your 1,500 test cases uploaded
4. **Monitoring** - Real-time metric dashboards

## Run Evaluation Tests

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Categories
```bash
# DeepEval metrics only
pytest tests/integration/test_deepeval_metrics.py -v

# RAG evaluation
pytest tests/component/layer3_retrieval/ -v

# Multi-turn conversations
pytest tests/integration/test_multi_turn.py -v
```

### Run with LangSmith Tracing
```bash
# All traces will appear in LangSmith dashboard
LANGCHAIN_TRACING_V2=true pytest tests/ -v
```

## Troubleshooting

### ❌ "LANGCHAIN_TRACING_V2 is not set"
- Check `.env` file exists (not `.env.example`)
- Ensure `LANGCHAIN_TRACING_V2=true` is set
- Restart terminal/IDE to reload environment

### ❌ "Agent connection failed"
- Verify agent is running: `curl https://designranga-repo-supportagent-1042667465329.us-central1.run.app/health`
- Check `AGENT_BASE_URL` in `.env`

### ❌ "OpenAI API error"
- Verify `OPENAI_API_KEY` in `.env`
- Check you have credits: https://platform.openai.com/account/usage

### ❌ "LangSmith upload failed"
- Verify `LANGCHAIN_API_KEY` is correct
- Check internet connection
- Ensure dataset files exist in `data/` directory

## Next Steps

### For Learning
- Read `LANGSMITH_IMPLEMENTATION_COMPLETE.md` for deep dive
- Study `LANGSMITH_SCOPE_AND_INTEGRATION.md` for architecture
- Review `DEEPEVAL_IMPLEMENTATION_COMPLETE.md` for metrics

### For Interviews
- Practice 5-minute demo walkthrough
- Take screenshots of LangSmith dashboard
- Prepare to explain: metrics, RAG eval, trace linking
- Run live evaluation during interview

### For Production
- Set up CI/CD with GitHub Actions (see `.github/workflows/ci.yml`)
- Configure monitoring alerts in LangSmith
- Schedule daily evaluation runs
- Track metrics over time

## Quick Commands Reference

```bash
# Verify everything works
python scripts/verify_setup.py

# Upload datasets to LangSmith
python scripts/langsmith_setup.py

# Run linked tracing examples
python examples/langsmith_linked_tracing_example.py

# Run all tests with tracing
pytest tests/ -v

# Run tests in parallel
pytest tests/ -n 4

# Generate HTML report
pytest tests/ --html=report.html --self-contained-html

# Run single test file
pytest tests/integration/test_deepeval_metrics.py -v

# Run tests matching pattern
pytest tests/ -k "empathy" -v
```

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    EVALUATION FRAMEWORK                         │
│                                                                 │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐ │
│  │   1,500      │──────▶   12 Metrics   │──────▶  LangSmith   │ │
│  │ Test Cases   │      │   Evaluation   │      │   Tracing    │ │
│  └──────────────┘      └──────────────┘      └──────────────┘ │
│                              │                       │          │
│                              │                       │          │
│                              ▼                       ▼          │
│                        ┌──────────────┐      ┌──────────────┐ │
│                        │ DeepEval     │      │ Experiments  │ │
│                        │ Safety       │      │ & Monitoring │ │
│                        └──────────────┘      └──────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ Test Agent via HTTP
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WOOCOMMERCE AI AGENT                         │
│                                                                 │
│  ┌──────────────┐      ┌──────────────┐      ┌──────────────┐ │
│  │   Layer 1    │──────▶   Layer 2     │──────▶   Layer 3    │ │
│  │  Containment │      │ Tool Routing │      │  Retrieval   │ │
│  └──────────────┘      └──────────────┘      └──────────────┘ │
│                                                      │          │
│                                                      ▼          │
│                        ┌──────────────┐      ┌──────────────┐ │
│                        │   Layer 4    │      │   Layer 5    │ │
│                        │  Generation  │◀─────│  Guardrails  │ │
│                        └──────────────┘      └──────────────┘ │
│                                                                 │
│  LangSmith Tracing: Internal operations (prompts, tools)       │
└─────────────────────────────────────────────────────────────────┘

Both traces linked via run_id for complete observability!
```

## Success Metrics

You'll know setup is working when:
- ✅ `verify_setup.py` completes without errors
- ✅ Traces appear in LangSmith dashboard
- ✅ Datasets uploaded to LangSmith
- ✅ Tests pass with metrics reported
- ✅ Agent traces link to evaluation traces

## Support

- **Documentation**: See `docs/` directory
- **Examples**: See `examples/` directory
- **Tests**: See `tests/` directory for usage patterns

---

**Time Investment**: ~5 minutes setup, lifetime of interview-ready portfolio project!

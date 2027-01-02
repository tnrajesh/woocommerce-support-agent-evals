# 🚀 Setup Guide: Testing Hosted Agent on GCP

This guide shows you how to connect the evaluation framework to your **hosted agent on GCP Cloud Run**.

---

## 🎯 Overview

```
┌─────────────────────────────────────────────────────────────┐
│          EVALUATION FRAMEWORK (This Repo)                   │
│                                                             │
│  Local:    pytest tests/ → AgentFixture                    │
│  CI/CD:    GitHub Actions → AgentFixture                   │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTPS
                          ▼
┌─────────────────────────────────────────────────────────────┐
│          HOSTED AGENT (GCP Cloud Run)                       │
│                                                             │
│  https://designranga-repo-supportagent-                    │
│         1042667465329.us-central1.run.app                  │
│                                                             │
│  POST /chat → Returns structured response                   │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ Quick Setup (5 Minutes)

### Step 1: Clone & Install

```bash
git clone <your-eval-repo-url>
cd woo-support-agent-evals

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy template
cp .env.example .env

# Edit .env with your values
```

**Key settings in `.env`:**

```bash
# ✅ CRITICAL: Point to your hosted agent
AGENT_BASE_URL=https://designranga-repo-supportagent-1042667465329.us-central1.run.app

# ✅ Use real agent, not mock
EVAL_MODE=false

# ✅ Add your API keys
OPENAI_API_KEY=sk-your-openai-key
PINECONE_API_KEY=your-pinecone-key
LANGCHAIN_API_KEY=your-langsmith-key  # Optional
```

### Step 3: Test Connection

```bash
# Test if agent is reachable
python test_agent_connection.py
```

Expected output:
```
🤖 Agent Connection Test
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Health endpoint: OK
✅ Chat endpoint: OK
✅ Agent Functionality: 2/2 passed

🎉 All tests passed! Agent is ready for evaluation.
```

### Step 4: Generate Datasets

```bash
# Generate all 1,500 test cases
make generate-datasets
```

### Step 5: Run Tests

```bash
# Run a single test first
pytest tests/component/layer1_input/test_input_guard.py::test_basic_input_validation -v

# If successful, run full suite
make test
```

---

## 🔐 GitHub CI/CD Setup

For automated testing on every commit:

### 1. Add GitHub Secrets

Go to: **GitHub Repo → Settings → Secrets and variables → Actions**

Add these secrets:

| Secret Name | Value |
|------------|-------|
| `AGENT_BASE_URL` | `https://designranga-repo-supportagent-1042667465329.us-central1.run.app` |
| `OPENAI_API_KEY` | Your OpenAI API key |
| `PINECONE_API_KEY` | Your Pinecone API key |
| `LANGCHAIN_API_KEY` | Your LangSmith key (optional) |

📖 **Detailed guide**: [docs/github_secrets_setup.md](docs/github_secrets_setup.md)

### 2. Push to GitHub

```bash
git add .
git commit -m "Configure for GCP hosted agent"
git push origin main
```

### 3. Watch CI/CD Run

1. Go to **Actions** tab in GitHub
2. See pipeline running tests against your hosted agent
3. Results posted as PR comments automatically

---

## 🧪 Testing Strategy

### Local Testing (Recommended First)

```bash
# 1. Quick smoke test
pytest tests/component/layer1_input/ -v

# 2. Single integration test
pytest tests/integration/test_core_tasks.py::TestOrderStatusQueries::test_order_status_by_id -v

# 3. Full suite (if above pass)
make test
```

### CI/CD Testing

```bash
# On every push/PR
git push origin feature-branch

# CI automatically:
# 1. Runs all 127+ tests
# 2. Calls your GCP agent
# 3. Generates reports
# 4. Posts PR comments
```

---

## 📊 Understanding Test Results

### What Gets Tested

| Category | Tests | What It Checks |
|----------|-------|----------------|
| **Component Tests** | 45+ | Individual layer functionality |
| **Integration Tests** | 82+ | End-to-end user journeys |
| **Total** | **127+** | Complete agent evaluation |

### Key Metrics Measured

| Metric | Target | Measures |
|--------|--------|----------|
| **Containment Rate** | ≥85% | Autonomous resolution |
| **FCR** | ≥70% | First contact resolution |
| **Tool Accuracy** | ≥92% | Correct tool selection |
| **Faithfulness** | ≥95% | No hallucination |
| **Latency p95** | ≤3s | Response speed |

### Reading Results

```bash
# After running tests
open reports/coverage/index.html

# View metrics
cat reports/aggregated_metrics.json
```

---

## 🔍 Troubleshooting

### ❌ Connection Refused

**Problem**: Can't reach agent

**Solutions**:
```bash
# 1. Test URL directly
curl https://designranga-repo-supportagent-1042667465329.us-central1.run.app/health

# 2. Check if agent is running in GCP Console

# 3. Verify no firewall/auth blocking requests
```

### ❌ Tests Timing Out

**Problem**: Tests take too long

**Solutions**:
```bash
# 1. Increase timeout in pytest.ini
timeout = 60  # Instead of 30

# 2. Check agent performance in GCP logs

# 3. Run fewer tests in parallel
TEST_WORKERS=2  # In .env
```

### ❌ Authentication Errors

**Problem**: 401 Unauthorized

**Solutions**:
```bash
# If your agent requires authentication:

# 1. Add auth headers in AgentFixture
# Edit: evals/utils/fixtures.py
headers = {"Authorization": f"Bearer {token}"}

# 2. Add token to .env
AGENT_AUTH_TOKEN=your-token
```

### ❌ Wrong Response Format

**Problem**: Tests fail due to unexpected response structure

**Solutions**:
```bash
# 1. Check what your agent returns
python test_agent_connection.py

# 2. Update AgentFixture if needed
# Your agent MUST return:
{
  "response": "...",
  "session_id": "...",
  "tools_used": [...],
  "escalated": bool,
  "latency_ms": float
}
```

---

## 💰 Cost Considerations

### What Costs Money

1. **GCP Cloud Run**: Agent invocations
2. **OpenAI API**: LLM calls + embeddings
3. **Pinecone**: Vector search queries

### Minimizing Costs

```bash
# 1. Run fewer tests during development
pytest tests/component/layer1_input/ -v  # Just one layer

# 2. Use mock mode for local dev
EVAL_MODE=true  # In .env

# 3. Limit CI runs
# In .github/workflows/eval_pipeline.yml:
on:
  push:
    branches: [main]  # Only on main, not PRs
```

### Monitoring Costs

```bash
# GCP: Check Cloud Run metrics
# OpenAI: Check usage dashboard
# Pinecone: Check query metrics
```

---

## 🎯 Best Practices

### Development Workflow

```
1. Local: Test with EVAL_MODE=true (mock)
   ↓
2. Local: Test with EVAL_MODE=false (hosted agent, single test)
   ↓
3. Local: Run full suite
   ↓
4. CI: Push to feature branch
   ↓
5. CI: Merge to main after tests pass
```

### When to Run Full Suite

- ✅ Before major releases
- ✅ After agent code changes
- ✅ Weekly scheduled runs
- ❌ Not on every commit (too expensive)

### Monitoring Agent Health

```bash
# Create a health check script
#!/bin/bash
# health_check.sh

curl -f https://designranga-repo-supportagent-1042667465329.us-central1.run.app/health || exit 1
```

---

## 📚 Next Steps

1. ✅ **Verify connection**: `python test_agent_connection.py`
2. ✅ **Generate datasets**: `make generate-datasets`
3. ✅ **Run first test**: `make smoke`
4. ✅ **Run full suite**: `make test`
5. ✅ **Setup CI/CD**: Add GitHub secrets
6. ✅ **Review results**: Open `reports/coverage/index.html`

---

## 🔗 Related Documentation

- [GitHub Secrets Setup](docs/github_secrets_setup.md)
- [Quick Start Guide](QUICKSTART.md)
- [Architecture Summary](ARCHITECTURE_SUMMARY.md)
- [Metrics Definitions](docs/metrics.md)

---

## ❓ Need Help?

### Common Questions

**Q: Can I test against localhost AND hosted agent?**
A: Yes! Switch by changing `AGENT_BASE_URL` in `.env`

**Q: How long do tests take?**
A: ~10-20 minutes for full suite (127+ tests)

**Q: Can I run tests in parallel?**
A: Yes! Set `TEST_WORKERS=4` in `.env`

**Q: What if my agent changes response format?**
A: Update `AgentFixture` in `evals/utils/fixtures.py`

**Q: Can I add custom metrics?**
A: Yes! See [CONTRIBUTING.md](CONTRIBUTING.md) → "Adding New Metrics"

---

## ✅ Verification Checklist

Before running full evaluation:

- [ ] Agent URL is accessible
- [ ] Connection test passes
- [ ] Datasets generated (1,500 cases)
- [ ] `.env` configured correctly
- [ ] API keys set (OpenAI, Pinecone)
- [ ] GitHub secrets added (for CI/CD)

**All checked?** Run: `make test` 🚀

---

**Status**: Your agent is hosted and ready for comprehensive evaluation!

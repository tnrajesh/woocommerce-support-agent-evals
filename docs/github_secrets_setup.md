# GitHub Secrets Setup Guide

This guide shows you how to configure GitHub Secrets for the CI/CD pipeline to test against your hosted agent.

---

## 🔐 Required Secrets

You need to add these secrets to your GitHub repository:

### 1. **AGENT_BASE_URL** ⭐ **CRITICAL**

Your GCP Cloud Run agent URL:

```
https://designranga-repo-supportagent-1042667465329.us-central1.run.app
```

### 2. **OPENAI_API_KEY**

Your OpenAI API key for:
- LLM calls in agent
- Embeddings for RAGAS metrics

### 3. **PINECONE_API_KEY**

Your Pinecone API key for:
- FAQ vector search testing

### 4. **LANGCHAIN_API_KEY**

Your LangSmith API key for:
- Tracing and observability
- Optional but recommended

---

## 📝 How to Add Secrets

### Step 1: Go to Repository Settings

1. Navigate to your GitHub repository
2. Click **Settings** (top right)
3. In left sidebar, click **Secrets and variables** → **Actions**

### Step 2: Add Each Secret

For each secret, click **New repository secret**:

#### Add AGENT_BASE_URL

- **Name**: `AGENT_BASE_URL`
- **Secret**: `https://designranga-repo-supportagent-1042667465329.us-central1.run.app`
- Click **Add secret**

#### Add OPENAI_API_KEY

- **Name**: `OPENAI_API_KEY`
- **Secret**: `sk-...your-key...`
- Click **Add secret**

#### Add PINECONE_API_KEY

- **Name**: `PINECONE_API_KEY`
- **Secret**: `your-pinecone-key`
- Click **Add secret**

#### Add LANGCHAIN_API_KEY (Optional)

- **Name**: `LANGCHAIN_API_KEY`
- **Secret**: `your-langsmith-key`
- Click **Add secret**

---

## ✅ Verification

After adding secrets, they should appear in your list:

```
AGENT_BASE_URL         ●●●●●●●●●●●●●●●●
OPENAI_API_KEY         ●●●●●●●●●●●●●●●●
PINECONE_API_KEY       ●●●●●●●●●●●●●●●●
LANGCHAIN_API_KEY      ●●●●●●●●●●●●●●●●
```

---

## 🧪 Test the Setup

### Local Testing (Before CI)

1. **Create `.env` file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env`** with your values:
   ```bash
   AGENT_BASE_URL=https://designranga-repo-supportagent-1042667465329.us-central1.run.app
   OPENAI_API_KEY=sk-your-key
   PINECONE_API_KEY=your-pinecone-key
   LANGCHAIN_API_KEY=your-langsmith-key
   EVAL_MODE=false  # Test against real agent
   ```

3. **Test connection**:
   ```bash
   # Install dependencies
   pip install -r requirements.txt
   
   # Generate datasets
   make generate-datasets
   
   # Run a single smoke test
   pytest tests/component/layer1_input/test_input_guard.py::test_basic_input_validation -v
   ```

### CI/CD Testing (After Setup)

Once secrets are configured:

1. **Push to GitHub**:
   ```bash
   git push origin main
   ```

2. **Check Actions tab** in GitHub:
   - Should see workflow running
   - Tests will call your GCP Cloud Run agent
   - Results will be posted as PR comments

---

## 🔧 Configuration Details

### How Secrets Are Used

In `.github/workflows/eval_pipeline.yml`:

```yaml
env:
  AGENT_BASE_URL: ${{ secrets.AGENT_BASE_URL }}
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  PINECONE_API_KEY: ${{ secrets.PINECONE_API_KEY }}
  LANGCHAIN_API_KEY: ${{ secrets.LANGCHAIN_API_KEY }}
  EVAL_MODE: 'false'  # Use real agent
```

### Local vs CI Configuration

| Setting | Local (`.env`) | CI (GitHub Secrets) |
|---------|---------------|---------------------|
| **AGENT_BASE_URL** | GCP URL | `secrets.AGENT_BASE_URL` |
| **EVAL_MODE** | `false` | `false` |
| **API Keys** | Your keys | GitHub Secrets |

---

## 🚨 Important Notes

### Security

- ✅ **Never commit** `.env` file (it's in `.gitignore`)
- ✅ **Never hardcode** API keys in code
- ✅ **Use secrets** for all sensitive values
- ✅ **Rotate keys** periodically

### Agent Availability

- ⚠️ CI tests will **fail** if agent is down
- ⚠️ Ensure GCP Cloud Run has **sufficient quota**
- ⚠️ Consider **rate limiting** in agent for test traffic

### Cost Considerations

- 💰 CI runs will call your **production agent**
- 💰 Each test suite run makes **multiple API calls**
- 💰 Monitor your **GCP billing** and **OpenAI usage**

---

## 🎯 Testing Strategy

### Recommended Approach

1. **Local testing first**:
   ```bash
   # Test against hosted agent locally
   make test
   ```

2. **Smoke test in CI**:
   ```bash
   # Run minimal tests
   pytest -m "smoke" -v
   ```

3. **Full test suite**:
   ```bash
   # Run complete evaluation
   make ci-test
   ```

### Controlling Test Scope in CI

You can limit tests to reduce costs:

```yaml
# In .github/workflows/eval_pipeline.yml
# Add conditions to skip expensive tests
if: github.event_name != 'pull_request'  # Only on main branch
```

Or use environment variables:

```bash
# In GitHub Secrets
TEST_WORKERS=2          # Reduce parallelism
ENABLE_SLOW_TESTS=false # Skip slow tests
```

---

## 🔗 Related Documentation

- [CI/CD Pipeline](.github/workflows/eval_pipeline.yml)
- [Environment Configuration](.env.example)
- [Quick Start Guide](../QUICKSTART.md)

---

## ❓ Troubleshooting

### Secret Not Working

1. **Check secret name** matches exactly (case-sensitive)
2. **Check secret value** has no extra spaces
3. **Re-add secret** if still failing

### Agent Connection Failed

1. **Verify URL** is accessible:
   ```bash
   curl https://designranga-repo-supportagent-1042667465329.us-central1.run.app/health
   ```

2. **Check GCP logs** for errors
3. **Verify authentication** if agent requires it

### Tests Timing Out

1. **Increase timeout** in pytest.ini:
   ```ini
   timeout = 60  # Increase from 30
   ```

2. **Check agent performance**
3. **Add retries** in AgentFixture

---

**Ready?** Add your secrets and push to GitHub to see the CI/CD pipeline in action! 🚀

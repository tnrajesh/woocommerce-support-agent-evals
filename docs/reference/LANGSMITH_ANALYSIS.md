# LangSmith Analysis & Recommendations

## Quick Answer

**Q: Is this repo LangSmith-connected?**

**A: Partially configured but NOT actively using LangSmith.**

**Status:**
- ✅ LangSmith **is configured** in `.env.example`
- ✅ LangChain **is installed** (`langchain = "^0.1.0"`)
- ❌ LangSmith **is NOT being used** in code
- ❌ No tracing, experiments, or monitoring implemented

---

## Current LangSmith Status

### ✅ What's Configured

**In `.env.example`:**
```bash
LANGCHAIN_API_KEY=your-langsmith-api-key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=woo-evals-test
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

**In `pyproject.toml`:**
```toml
langchain = "^0.1.0"
langchain-openai = "^0.0.5"
langgraph = "^0.0.20"
```

### ❌ What's NOT Implemented

- No LangSmith tracing in code
- No experiments setup
- No datasets in LangSmith
- No monitoring dashboards
- No prompt versioning
- No A/B testing

---

## 🎯 Benefits of Connecting to LangSmith

### 1. **Observability & Debugging** ⭐⭐⭐⭐⭐

**What it does:**
- **Trace every LLM call** in your agent
- See inputs, outputs, latency, tokens, costs
- Debug failures with full execution trace
- Identify bottlenecks in your agent pipeline

**Example:**
```
Customer Query: "Where is my order?"
  ↓
Layer 1: Input Guard (50ms, $0.001)
  ↓
Layer 2: Tool Routing → selected get_order_by_id (200ms, $0.005)
  ↓
Layer 3: get_order_by_id API call (1.2s, $0)
  ↓
Layer 4: Generate Response (800ms, $0.008)
  ↓
Layer 5: Output Validation (30ms, $0.001)
  ↓
Total: 2.28s, $0.015
```

**Benefits for your WooCommerce agent:**
- Debug slow responses (see which layer is slow)
- Track costs per query type (order status vs refund vs FAQ)
- Identify which tools are being called incorrectly
- Find prompt engineering issues

---

### 2. **Experiments & A/B Testing** ⭐⭐⭐⭐⭐

**What it does:**
- Run controlled experiments with different prompts
- Compare agent versions side-by-side
- Track metrics across experiments
- Statistical significance testing

**Example Experiments:**

#### Experiment 1: Empathy Prompt Comparison
```python
# Baseline prompt
prompt_v1 = "You are a customer support agent."

# Empathy-focused prompt
prompt_v2 = "You are a empathetic customer support agent. Always acknowledge customer emotions."

# Compare empathy scores
baseline_empathy: 0.65
new_prompt_empathy: 0.82 (+26% improvement ✅)
```

#### Experiment 2: Tool Selection Temperature
```python
# Test different temperatures for tool selection
temperatures = [0.0, 0.3, 0.7]

# Results:
temp_0.0: tool_accuracy=0.95, creativity=low
temp_0.3: tool_accuracy=0.92, creativity=medium ← Best balance
temp_0.7: tool_accuracy=0.78, creativity=high
```

#### Experiment 3: RAG Top-K Tuning
```python
# Test different top_k values for FAQ retrieval
top_k_values = [3, 5, 10]

# Results:
top_k=3: precision=0.92, recall=0.75, latency=0.5s
top_k=5: precision=0.88, recall=0.85, latency=0.8s ← Best balance
top_k=10: precision=0.75, recall=0.90, latency=1.2s
```

**Benefits for your agent:**
- Test empathy prompts vs baseline
- Compare policy compliance across prompt versions
- Optimize tool selection accuracy
- Find best RAG parameters (top_k, score threshold)

---

### 3. **Dataset Management** ⭐⭐⭐⭐

**What it does:**
- Store test cases in LangSmith
- Version control your datasets
- Share datasets across team
- Run evaluations on cloud datasets

**Example:**
```python
# Store your 1,500 test cases in LangSmith
from langsmith import Client

client = Client()

# Upload dataset
client.create_dataset("woo-core-tasks", description="600 core task cases")
client.create_examples(
    dataset_name="woo-core-tasks",
    inputs=[{"question": q} for q in questions],
    outputs=[{"expected": e} for e in expected_responses]
)

# Run evaluation
results = client.evaluate(
    dataset_name="woo-core-tasks",
    llm_or_chain=your_agent,
    evaluators=[empathy_metric, toxicity_metric]
)
```

**Benefits:**
- Centralized dataset management
- Team collaboration on test cases
- Version control (track dataset changes)
- Cloud-based evaluation (no local resources needed)

---

### 4. **Monitoring & Alerting** ⭐⭐⭐⭐

**What it does:**
- Monitor production agent performance
- Set up alerts for metric degradation
- Track costs over time
- Identify usage patterns

**Example Alerts:**
```yaml
alerts:
  - metric: empathy_score
    threshold: < 0.60
    action: "Email team + Slack notification"
  
  - metric: toxicity_score
    threshold: > 0.5
    action: "Immediate page on-call engineer"
  
  - metric: p95_latency
    threshold: > 4.0s
    action: "Create incident ticket"
  
  - metric: daily_cost
    threshold: > $100
    action: "Email finance team"
```

**Benefits:**
- Catch regressions before customers notice
- Cost control (budget alerts)
- SLA monitoring (latency, availability)
- Usage insights (which queries are most common)

---

### 5. **Prompt Versioning & Management** ⭐⭐⭐⭐

**What it does:**
- Version control your prompts
- Rollback to previous versions
- Compare prompt performance
- Share prompts across team

**Example:**
```python
# Empathy prompt v1.0
"You are a customer support agent."
↓ Empathy score: 0.65

# Empathy prompt v2.0
"You are an empathetic customer support agent. Always acknowledge emotions."
↓ Empathy score: 0.75 (+15%)

# Empathy prompt v3.0
"You are an empathetic customer support agent. Steps:
1. Acknowledge the customer's emotion
2. Apologize if appropriate
3. Offer a helpful solution"
↓ Empathy score: 0.82 (+9%)

# Deploy v3.0 to production ✅
```

**Benefits:**
- Track prompt evolution
- Easy rollback if new prompt performs worse
- Collaborate on prompt engineering
- Document why changes were made

---

### 6. **Team Collaboration** ⭐⭐⭐

**What it does:**
- Share traces with team members
- Collaborative debugging
- Comment on specific traces
- Share insights

**Example Use Cases:**
- PM: "Why did the agent escalate this query?"
- Engineer: "See trace #12345 - tool selection confidence was low (0.42)"
- PM: "Can we improve that?"
- Engineer: "Yes, I'll try a more specific prompt. See experiment #67"

---

## 🎯 Should You Connect to LangSmith?

### ✅ YES, if you want to:

1. **Debug agent behavior** in production
   - "Why did my agent choose the wrong tool?"
   - "Why is latency suddenly high?"
   - "Where are costs coming from?"

2. **Run experiments** systematically
   - Compare empathy prompts
   - Optimize RAG parameters
   - A/B test different agent versions

3. **Monitor production** performance
   - Track metrics over time
   - Get alerted on regressions
   - Optimize costs

4. **Collaborate with team**
   - Share traces and insights
   - Centralized dataset management
   - Prompt versioning

### ❌ NO (or not yet), if:

1. **You're still in early development**
   - Local testing is sufficient
   - No production traffic yet
   - No budget for additional tools

2. **You only care about offline evaluation**
   - Your pytest tests are enough
   - No need for cloud platform
   - Cost-sensitive

3. **You don't have production deployment**
   - No live agent to monitor
   - Just building evaluation framework
   - Not ready for observability

---

## 💰 Cost Consideration

### LangSmith Pricing (as of 2024)

| Plan | Price | Traces/Month | Team Size | Best For |
|------|-------|--------------|-----------|----------|
| **Developer** | Free | 5,000 | 1 user | Development, learning |
| **Plus** | $39/mo | 100,000 | 5 users | Small teams, production |
| **Enterprise** | Custom | Unlimited | Unlimited | Large scale |

**For your use case:**
- **Development/Testing**: Free tier is enough (5,000 traces)
- **Production monitoring**: Plus ($39/mo) for 100k traces
- **Large scale**: Enterprise for unlimited

---

## 🚀 Implementation Guide

### Option 1: Quick Integration (30 minutes)

#### Step 1: Get API Key
1. Sign up at https://smith.langchain.com
2. Create API key
3. Add to `.env`:
   ```bash
   LANGCHAIN_API_KEY=ls-your-key-here
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_PROJECT=woo-support-agent-evals
   ```

#### Step 2: Wrap Your Agent
```python
# evals/utils/fixtures.py
from langchain.callbacks import LangChainTracer

class AgentFixture:
    def __init__(self):
        self.tracer = LangChainTracer(project_name="woo-support-agent-evals")
    
    def chat(self, message: str, conversation_history: list = None):
        # Add tracing to agent calls
        with self.tracer.start_trace(name="agent_chat", inputs={"message": message}):
            response = self._call_agent_api(message, conversation_history)
            self.tracer.end_trace(outputs={"response": response})
            return response
```

#### Step 3: Run Tests
```bash
# All traces will be sent to LangSmith
pytest tests/integration/test_core_tasks.py -v

# View traces at: https://smith.langchain.com
```

---

### Option 2: Full Integration with Experiments (2 hours)

#### Step 1: Create Datasets in LangSmith
```python
# scripts/upload_datasets_to_langsmith.py
from langsmith import Client
import json

client = Client()

# Upload core tasks dataset
with open("data/core_tasks.json") as f:
    core_tasks = json.load(f)

client.create_dataset(
    dataset_name="woo-core-tasks-v1",
    description="600 core support task test cases"
)

for case in core_tasks:
    client.create_example(
        dataset_name="woo-core-tasks-v1",
        inputs={"question": case["question"]},
        outputs={"expected_tools": case["expected_tools"]}
    )
```

#### Step 2: Run Experiments
```python
# scripts/run_empathy_experiment.py
from langsmith import Client
from evals.metrics import EmpathyMetric

client = Client()

# Experiment: Compare baseline vs empathy-focused prompt
baseline_results = client.evaluate(
    dataset_name="woo-core-tasks-v1",
    llm_or_chain=agent_baseline,
    evaluators=[EmpathyMetric()],
    experiment_name="baseline-empathy"
)

empathy_prompt_results = client.evaluate(
    dataset_name="woo-core-tasks-v1",
    llm_or_chain=agent_with_empathy_prompt,
    evaluators=[EmpathyMetric()],
    experiment_name="empathy-prompt-v2"
)

# Compare results
print(f"Baseline empathy: {baseline_results['empathy_score']}")
print(f"New prompt empathy: {empathy_prompt_results['empathy_score']}")
```

#### Step 3: Set Up Monitoring
```python
# evals/monitoring/langsmith_monitor.py
from langsmith import Client

client = Client()

# Set up alert rules
client.create_alert_rule(
    name="Empathy Score Drop",
    condition="empathy_score < 0.60",
    actions=["email", "slack"],
    recipients=["team@example.com"]
)

client.create_alert_rule(
    name="High Toxicity",
    condition="toxicity_score > 0.5",
    actions=["page", "slack"],
    recipients=["oncall@example.com"]
)
```

---

## 🎓 Best Practices

### 1. Start Small
```python
# Don't trace everything at once
# Start with a single test file
@pytest.mark.langsmith
def test_empathy_with_tracing(agent):
    # Only these tests send traces to LangSmith
    ...
```

### 2. Use Projects to Organize
```python
# Different projects for different purposes
development: LANGCHAIN_PROJECT=woo-dev
staging: LANGCHAIN_PROJECT=woo-staging
production: LANGCHAIN_PROJECT=woo-prod
experiments: LANGCHAIN_PROJECT=woo-experiments
```

### 3. Tag Traces
```python
# Add metadata to traces
with tracer.start_trace(
    name="agent_chat",
    tags=["empathy-test", "frustrated-customer"],
    metadata={"test_id": "emp_001", "agent_version": "v2.0"}
):
    ...
```

### 4. Don't Trace Unit Tests
```python
# Only trace integration tests
# Unit tests are too fast and frequent

# ❌ Don't trace:
tests/unit/ (too many, too fast)

# ✅ Do trace:
tests/integration/ (valuable insights)
```

---

## 📊 Comparison: With vs Without LangSmith

| Capability | Without LangSmith | With LangSmith |
|------------|-------------------|----------------|
| **Debugging** | Print statements, logs | Full trace visualization |
| **Experiments** | Manual comparison | Built-in A/B testing |
| **Datasets** | Local JSON files | Cloud-hosted, versioned |
| **Monitoring** | Custom scripts | Dashboard + alerts |
| **Cost Tracking** | Manual calculation | Automatic per-query tracking |
| **Team Collaboration** | Slack screenshots | Shared traces, comments |
| **Prompt Versioning** | Git commits | Built-in versioning |
| **Production Insights** | Limited | Full observability |

---

## 🎯 Recommendation for Your WooCommerce Agent

### Phase 1: Now (Evaluation Framework Focus)
**Recommendation: NO (not yet)**

**Why:**
- Your evaluation framework is local pytest-based (which is good!)
- No production deployment yet
- Focus should be on building comprehensive tests first
- LangSmith adds complexity without immediate value

**What to do:**
- Continue building evaluation tests (you're doing great!)
- Keep LangSmith configuration in `.env.example` (already there)
- Document LangSmith integration for future (this doc!)

---

### Phase 2: Pre-Production (1-2 months)
**Recommendation: YES (start small)**

**Why:**
- Agent is ready for deployment
- Want to debug production issues
- Need to monitor performance
- Team wants observability

**What to do:**
1. Sign up for free LangSmith account
2. Add tracing to integration tests only
3. Run a few experiments (empathy prompts, RAG parameters)
4. See if insights are valuable before production

---

### Phase 3: Production (3+ months)
**Recommendation: YES (full integration)**

**Why:**
- Agent is in production with real traffic
- Need monitoring and alerting
- Want to optimize based on real usage
- Team needs collaboration tools

**What to do:**
1. Upgrade to Plus plan ($39/mo)
2. Full tracing in production
3. Set up monitoring dashboards
4. Configure alerts for regressions
5. Run regular experiments to improve

---

## ✅ Summary

### Current Status
- ❌ LangSmith configured but NOT used
- ✅ Can be enabled in < 30 minutes
- ✅ Already have LangChain installed

### Benefits of LangSmith
1. ⭐⭐⭐⭐⭐ **Observability** - Debug agent behavior
2. ⭐⭐⭐⭐⭐ **Experiments** - A/B test prompts, parameters
3. ⭐⭐⭐⭐ **Datasets** - Cloud-hosted, versioned
4. ⭐⭐⭐⭐ **Monitoring** - Production alerts
5. ⭐⭐⭐⭐ **Prompts** - Version control
6. ⭐⭐⭐ **Collaboration** - Share traces, insights

### Recommendation
- **Now**: Focus on evaluation tests (NO LangSmith)
- **Pre-production**: Start experiments (FREE LangSmith)
- **Production**: Full monitoring (PAID LangSmith $39/mo)

### Next Steps
1. **Finish evaluation framework** (you're almost done!)
2. **Deploy agent to staging**
3. **Enable LangSmith tracing for experiments**
4. **Run empathy/policy compliance experiments**
5. **Deploy to production with monitoring**

---

## 📚 Documentation

- **LangSmith Docs**: https://docs.langchain.com/langsmith
- **Pricing**: https://www.langchain.com/pricing
- **This Analysis**: [`LANGSMITH_ANALYSIS.md`](LANGSMITH_ANALYSIS.md)

---

**Decision:** Start with offline evaluation (current approach), add LangSmith later when ready for production. Your framework doesn't need it yet, but it will be valuable in production! 🎯

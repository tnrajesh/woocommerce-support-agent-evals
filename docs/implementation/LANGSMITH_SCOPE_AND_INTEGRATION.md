# LangSmith Scope: Agent vs Evaluation Framework

## Quick Answer

**Q: Does my agent already have LangSmith traceability? Will this interfere?**

**A: YES, your agent has its own tracing (returns `run_id`). NO, they don't interfere—they work at different scopes and complement each other perfectly!**

---

## 🎯 Two Separate Scopes

### Your Agent's LangSmith Tracing (Scope 1)
**What it traces:** Internal agent operations

```
Agent Trace (run_id: abc123):
├─ Layer 1: Input Guard
│   ├─ Injection detection
│   ├─ Language detection
│   └─ Input validation
├─ Layer 2: Tool Routing (LLM call)
│   ├─ Prompt: "Select tools for query"
│   ├─ Output: ["get_order_by_id"]
│   └─ Confidence: 0.87
├─ Layer 3: Tool Execution
│   └─ get_order_by_id(1001) → order data
├─ Layer 4: Response Generation (LLM call)
│   ├─ Prompt: "Generate response..."
│   ├─ Output: "Your order #1001..."
│   └─ Tokens: 150
└─ Layer 5: Output Validation
    └─ Safety check passed
```

**Purpose:** Debug agent internals, optimize prompts, track costs

---

### Your Evaluation Framework's LangSmith Tracing (Scope 2)
**What it traces:** Evaluation runs and experiments

```
Evaluation Trace (run_id: xyz789):
├─ Test Case: "Where is my order #1001?"
├─ Agent Call (links to agent's run_id: abc123)
│   └─ Response: "Your order #1001..."
├─ Metrics Evaluation
│   ├─ Empathy: 0.82 ✅
│   ├─ Toxicity: 0.12 ✅
│   ├─ Tool Accuracy: 1.0 ✅
│   └─ Latency: 2.3s ✅
└─ Test Result: PASSED
```

**Purpose:** Track evaluation runs, compare experiments, aggregate metrics

---

## 📊 How They Work Together (No Interference!)

### Scenario: Running an Evaluation Test

```python
# Your evaluation code
@trace_agent_call(name="empathy_test")  # ← Evaluation framework trace
def test_empathy(agent):
    response = agent.chat("I'm frustrated!")  # ← Agent's own trace
    
    result = empathy_metric.measure({
        "question": "I'm frustrated!",
        "response": response
    })
    
    return result

# What happens:
# 1. Evaluation framework creates trace "empathy_test" (xyz789)
# 2. Agent call creates its own trace internally (abc123)
# 3. Agent returns run_id: abc123 in response
# 4. Evaluation framework links to agent's run_id
# 5. Both traces visible in LangSmith, connected!
```

### LangSmith Dashboard View:

```
Project: woo-evals-test (Evaluation Framework)
├─ Trace: empathy_test (xyz789)
│   ├─ Input: "I'm frustrated!"
│   ├─ Agent Call → run_id: abc123 (linked)
│   └─ Metrics: empathy=0.82

Project: woo-support-agent (Your Agent)
├─ Trace: agent_chat (abc123)
│   ├─ Layer 1: Input Guard
│   ├─ Layer 2: Tool Routing
│   ├─ Layer 3: Retrieval
│   ├─ Layer 4: Generation
│   └─ Layer 5: Output
```

**Result:** You get **both perspectives**:
- Agent's internal operations (layers, prompts, tools)
- Evaluation metrics (empathy, toxicity, accuracy)

---

## 🎓 Benefits of Having Both

### 1. **Deep Debugging**

**Scenario:** Empathy score suddenly drops from 0.82 to 0.55

**With Agent Trace Only:**
- ❌ "Empathy dropped but why?"
- ❌ Can't see what changed

**With Agent + Evaluation Traces:**
- ✅ Evaluation trace shows: empathy=0.55 (failed)
- ✅ Click linked agent trace (run_id)
- ✅ See: Layer 4 prompt was truncated (token limit)
- ✅ Root cause: New prompt too long, response quality degraded

---

### 2. **Cost Attribution**

**Scenario:** Daily costs increased from $50 to $120

**With Agent Trace Only:**
- ❌ "Costs up, but which queries are expensive?"

**With Agent + Evaluation Traces:**
- ✅ Evaluation shows: Multi-turn tests cost 3x more
- ✅ Agent trace shows: Each turn = 2 LLM calls (routing + generation)
- ✅ Root cause: Multi-turn logic inefficient
- ✅ Fix: Cache routing decisions across turns

---

### 3. **Experiment Analysis**

**Scenario:** Testing new empathy prompt

**With Agent Trace Only:**
- ❌ "New prompt changes agent behavior, but is it better?"

**With Agent + Evaluation Traces:**
- ✅ Evaluation: Baseline empathy=0.65, Variant empathy=0.82
- ✅ Agent trace: Variant prompt adds "I understand" phrase
- ✅ Agent trace: Token usage +15%, latency +200ms
- ✅ Decision: Accept tradeoff (empathy ↑26%, cost ↑15%)

---

## 🔧 Integration Pattern

### Your Evaluation Framework Should:

1. **Call agent as black box**
   ```python
   response = agent.chat("Where is my order?")
   # Agent handles its own tracing internally
   ```

2. **Link to agent's trace**
   ```python
   agent_run_id = response.get("run_id")  # Agent provides this
   
   # Store in evaluation trace
   with AgentCallTracer("eval_test") as tracer:
       tracer.add_metadata("agent_run_id", agent_run_id)
       tracer.add_metadata("agent_trace_url", f"https://smith.langchain.com/.../{agent_run_id}")
   ```

3. **Trace evaluation metrics**
   ```python
   @trace_agent_call(name="empathy_evaluation")
   def evaluate_empathy(response):
       return empathy_metric.measure(response)
   ```

---

## 🎯 Recommended Configuration

### Your Agent's LangSmith (Production)
```bash
# Agent's .env
LANGCHAIN_PROJECT=woo-support-agent
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-agent-key
```

**Purpose:** Production monitoring, agent debugging

---

### Your Evaluation Framework's LangSmith (Testing)
```bash
# Evaluation framework's .env
LANGCHAIN_PROJECT=woo-evals-test
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-evals-key  # Can be same or different
```

**Purpose:** Experiments, metric tracking, evaluation runs

---

## 🚫 What NOT to Do

### ❌ Don't Double-Trace Agent Calls

**BAD:**
```python
# DON'T wrap agent.chat() with @traceable again
from langsmith import traceable

@traceable  # ❌ Agent already traces this!
def call_agent(message):
    return agent.chat(message)
```

**Why bad:**
- Creates redundant trace
- Confusing nested traces
- Extra API calls to LangSmith

---

### ✅ DO Trace Evaluation Logic

**GOOD:**
```python
@trace_agent_call(name="empathy_evaluation")  # ✅ Trace evaluation
def evaluate_empathy(question, response):
    # This is evaluation framework code, not agent code
    result = empathy_metric.measure({
        "question": question,
        "response": response
    })
    return result
```

**Why good:**
- Separate concerns
- Agent traces agent, evaluation traces evaluation
- Clear boundaries

---

## 📋 Scope Comparison

| Aspect | Agent's LangSmith | Evaluation Framework's LangSmith |
|--------|-------------------|----------------------------------|
| **Project** | `woo-support-agent` | `woo-evals-test` |
| **What's Traced** | Internal layers, LLM calls, tools | Test runs, metrics, experiments |
| **When Active** | Production + Testing | Testing only |
| **Trace Depth** | Deep (5 layers, every LLM call) | Shallow (black-box agent call + metrics) |
| **Purpose** | Debug agent, optimize prompts | Compare experiments, track metrics |
| **Audience** | Engineers debugging agent | Engineers running evaluations |
| **Data** | Prompts, tokens, latency | Metrics scores, pass/fail |

---

## 🎓 Interview Talking Points

### "How do you handle tracing in a distributed system?"

**Answer:**
"I use **layered tracing** with clear boundaries:

1. **Agent Layer**: The agent has its own LangSmith tracing (project: `woo-support-agent`) that tracks internal operations—5 layers, every LLM call, tool execution, token usage.

2. **Evaluation Layer**: My evaluation framework also uses LangSmith (project: `woo-evals-test`) but at a different scope—it traces test runs, metric evaluations, and experiments.

3. **Integration**: When the evaluation framework calls the agent, the agent returns its `run_id`. The evaluation trace stores this run_id, creating a **linked trace**. In LangSmith, I can see:
   - Evaluation perspective: 'Empathy score dropped to 0.55'
   - Agent perspective: 'Layer 4 prompt was truncated'
   - Root cause: New prompt exceeded token limit

This separation of concerns means:
- No interference (different trace scopes)
- Complete visibility (both perspectives)
- Easy debugging (follow links between traces)"

---

### "Won't this create duplicate traces?"

**Answer:**
"No, because they trace **different operations**:

- **Agent trace**: Internal operations (what the agent does)
- **Evaluation trace**: External validation (how well the agent does)

It's like having:
- Application logs (agent): 'User query processed in 2.3s, used 3 tools'
- Test logs (evaluation): 'Test passed, empathy=0.82, toxicity=0.12'

Both are valuable, neither duplicates the other."

---

## 🔄 Complete Flow Example

### Scenario: Run Empathy Experiment

```python
# 1. Evaluation framework starts trace
with AgentCallTracer("empathy_experiment", inputs={"prompt": "v2"}) as tracer:
    
    # 2. Call agent (agent creates its own trace internally)
    response = agent.chat("I'm frustrated!")
    # Agent returns: {"response": "...", "run_id": "abc123"}
    
    # 3. Link traces
    tracer.add_metadata("agent_run_id", response["run_id"])
    
    # 4. Evaluate (traced separately)
    with AgentCallTracer("empathy_metric") as metric_tracer:
        result = empathy_metric.measure({
            "question": "I'm frustrated!",
            "response": response
        })
        metric_tracer.set_outputs({"empathy_score": result["score"]})
    
    # 5. Set outputs
    tracer.set_outputs({
        "empathy_score": result["score"],
        "passed": result["passed"]
    })

# Result in LangSmith:
# Trace 1 (Evaluation): empathy_experiment
#   ├─ agent_run_id: abc123 (link)
#   └─ empathy_score: 0.82
#
# Trace 2 (Agent): agent_chat [abc123]
#   ├─ Layer 1-5 details
#   └─ Response generated
#
# Trace 3 (Evaluation): empathy_metric
#   └─ Metric calculation details
```

---

## ✅ Summary

### Your Agent Already Has LangSmith ✅
- Returns `run_id` in responses
- Traces internal operations (layers, prompts, tools)
- Project: `woo-support-agent`

### Your Evaluation Framework Also Has LangSmith ✅
- Traces test runs and experiments
- Tracks metric evaluations
- Project: `woo-evals-test`

### They Work Together (No Interference) ✅
- **Different scopes**: Agent internals vs evaluation metrics
- **Different projects**: Separate dashboards
- **Linked traces**: Evaluation stores agent's run_id
- **Complete visibility**: Both perspectives available

### Benefits ✅
- Deep debugging (find root causes faster)
- Cost attribution (which tests are expensive)
- Experiment analysis (see what changed and why)
- Production monitoring (agent traces) + Evaluation tracking (framework traces)

---

## 🚀 Recommendation

**Keep both!** They complement each other:

1. **Agent's tracing**: Debug internal behavior, optimize prompts, track production
2. **Evaluation framework's tracing**: Run experiments, compare metrics, validate changes

**Projects:**
```bash
# Agent (production + testing)
LANGCHAIN_PROJECT=woo-support-agent

# Evaluation framework (testing only)
LANGCHAIN_PROJECT=woo-evals-test
```

**Result:** Complete observability at both levels! 🎉

---

**For Interviews:** This demonstrates understanding of:
- Distributed tracing
- Separation of concerns
- System integration
- Production observability

You can confidently say: *"I implemented layered tracing with clear boundaries—the agent traces its internals, the evaluation framework traces metrics, and they link together for complete visibility."*

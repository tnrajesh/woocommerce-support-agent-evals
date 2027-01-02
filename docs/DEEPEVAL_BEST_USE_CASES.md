# DeepEval: Best Use Cases & When to Use

## Overview

DeepEval offers **50+ evaluation metrics** using LLM-as-a-judge (and Jev-as-a-judge). This guide explains which metrics are best suited for different scenarios and when to use DeepEval vs. alternatives (RAGAS, custom metrics).

---

## 🎯 DeepEval's Sweet Spot

DeepEval excels at:

1. **Safety & Security Evaluation** (Hallucination, Toxicity, Bias, PII)
2. **Custom Criteria with G-Eval** (Define your own evaluation in natural language)
3. **AI Agent Evaluation** (Tool selection, trajectory, task completion)
4. **Multi-turn Conversations** (Context retention, turn relevancy)
5. **Deterministic Scoring** (Using DAG metrics)

---

## 📊 DeepEval vs. RAGAS vs. Custom Metrics

### Quick Comparison

| Metric Type | DeepEval | RAGAS | Custom | When to Use |
|-------------|----------|-------|--------|-------------|
| **Answer Relevancy** | ✅ Good | ✅ Better | ⚠️ Hard | RAGAS (optimized for RAG) |
| **Faithfulness** | ✅ Good | ✅ Better | ⚠️ Hard | RAGAS (RAG-specific) |
| **Context Precision/Recall** | ❌ No | ✅ Yes | ⚠️ Hard | RAGAS only |
| **Hallucination** | ✅ **Best** | ⚠️ Similar | ⚠️ Hard | **DeepEval** (more flexible) |
| **Toxicity** | ✅ **Best** | ❌ No | ⚠️ Moderate | **DeepEval** only |
| **Bias** | ✅ **Best** | ❌ No | ⚠️ Hard | **DeepEval** only |
| **PII Detection** | ✅ Good | ❌ No | ✅ Easy | Custom (rule-based faster) |
| **Tool Selection** | ✅ **Best** | ❌ No | ✅ Easy | **DeepEval** for agents, Custom for simple |
| **Custom Criteria** | ✅ **Best** (G-Eval) | ❌ No | ✅ Flexible | **DeepEval** G-Eval is easiest |
| **Latency** | ❌ No | ❌ No | ✅ Easy | **Custom** (direct measurement) |
| **Containment Rate** | ❌ No | ❌ No | ✅ Easy | **Custom** (business logic) |
| **FCR** | ❌ No | ❌ No | ✅ Easy | **Custom** (business logic) |

---

## 🎯 When to Use DeepEval Metrics

### 1. **Safety & Security Metrics** ⭐⭐⭐⭐⭐

**Use DeepEval for:**

#### Hallucination Detection
```python
from deepeval.metrics import HallucinationMetric

# Best for: Non-RAG scenarios with ground-truth context
metric = HallucinationMetric(threshold=0.5)

# When to use:
# ✅ You have curated, trusted context (not retrieval)
# ✅ You want to check if output contradicts known facts
# ❌ Don't use for RAG (use Faithfulness instead)
```

**Best suited for:**
- Chatbots with hardcoded knowledge base
- Generated content validation
- Customer support with fixed policies

---

#### Toxicity Detection
```python
from deepeval.metrics import ToxicityMetric

# Best for: Detecting harmful, offensive, or inappropriate content
metric = ToxicityMetric(threshold=0.5)

# When to use:
# ✅ User-facing applications (chatbots, forums)
# ✅ Content moderation
# ✅ Customer support responses
# ❌ Don't use for internal tools (overhead not worth it)
```

**Best suited for:**
- Public-facing chatbots
- Social media content generation
- Customer-facing AI agents

**Why DeepEval?**
- Industry-standard toxicity classifiers
- Better than custom regex or keyword matching
- Handles subtle toxicity (sarcasm, implicit bias)

---

#### Bias Detection
```python
from deepeval.metrics import BiasMetric

# Best for: Detecting gender, racial, political bias
metric = BiasMetric(threshold=0.5)

# When to use:
# ✅ HR chatbots (hiring, performance reviews)
# ✅ Content generation (marketing copy, articles)
# ✅ Customer segmentation
# ❌ Don't use for internal logs or technical docs
```

**Best suited for:**
- HR & recruiting AI tools
- Content generation platforms
- Decision-making systems

**Why DeepEval?**
- Comprehensive bias taxonomy
- Better than manual bias word lists
- Contextual understanding

---

### 2. **Custom Evaluation Criteria with G-Eval** ⭐⭐⭐⭐⭐

**Use DeepEval's G-Eval when:**

```python
from deepeval.metrics import GEval

# Define your own criteria in natural language!
metric = GEval(
    name="Empathy Score",
    criteria="Determine whether the response shows empathy and understanding",
    evaluation_steps=[
        "Check if the response acknowledges customer's frustration",
        "Verify if apologetic language is used where appropriate",
        "Check if helpful solutions are offered"
    ],
    threshold=0.7
)

# When to use:
# ✅ You have specific business requirements
# ✅ Standard metrics don't capture your needs
# ✅ You want to test brand voice, tone, style
```

**Best suited for:**
- Brand voice compliance ("Does this sound like our brand?")
- Business-specific criteria ("Does it follow our refund policy?")
- Soft skills (empathy, professionalism, clarity)
- Domain-specific quality (medical accuracy, legal compliance)

**Why DeepEval G-Eval?**
- **No code required** (define criteria in plain English)
- State-of-the-art LLM-as-a-judge
- Flexible for any use case
- More reliable than custom prompts

**Example Use Cases:**
```python
# 1. Brand Voice
GEval(
    name="Brand Voice",
    criteria="Response matches the friendly, approachable tone of our brand",
    evaluation_steps=["Check for casual language", "Verify emoji usage is appropriate"]
)

# 2. Policy Compliance
GEval(
    name="Refund Policy Compliance",
    criteria="Response correctly cites our 30-day refund policy",
    evaluation_steps=["Check if 30-day window is mentioned", "Verify conditions are stated"]
)

# 3. Completeness
GEval(
    name="Completeness",
    criteria="Response addresses all parts of the customer's question",
    evaluation_steps=["Identify all questions in input", "Check each is answered"]
)
```

---

### 3. **AI Agent Evaluation** ⭐⭐⭐⭐⭐

**Use DeepEval for agentic workflows:**

#### Tool Correctness
```python
from deepeval.metrics import ToolCorrectnessMetric

# Best for: Validating tool selection and arguments
metric = ToolCorrectnessMetric(threshold=0.5)

# When to use:
# ✅ Your agent uses multiple tools (API calls, databases, search)
# ✅ Tool selection is critical to success
# ✅ You want to validate tool arguments
```

**Best suited for:**
- Multi-tool AI agents
- Function calling validation
- API orchestration agents

**Why DeepEval?**
- Understands tool semantics
- Validates both tool selection AND arguments
- Better than simple tool name matching

---

#### Task Completion
```python
from deepeval.metrics import TaskCompletionMetric

# Best for: End-to-end agent evaluation
metric = TaskCompletionMetric(threshold=0.7)

# When to use:
# ✅ Complex multi-step agent workflows
# ✅ You want to evaluate complete trajectories
# ✅ Success depends on multiple tool calls
```

**Best suited for:**
- Travel planning agents
- E-commerce shopping assistants
- Research/analysis agents

---

### 4. **Multi-turn Conversation Evaluation** ⭐⭐⭐⭐

```python
from deepeval.metrics import ConversationRelevancyMetric, KnowledgeRetentionMetric

# Best for: Chatbots with conversation history
relevancy_metric = ConversationRelevancyMetric(threshold=0.7)
retention_metric = KnowledgeRetentionMetric(threshold=0.8)

# When to use:
# ✅ Multi-turn chatbots
# ✅ Context retention is critical
# ✅ Conversations span multiple topics
```

**Best suited for:**
- Customer support chatbots
- Virtual assistants (Alexa, Google Assistant style)
- Therapy/coaching bots

**Why DeepEval?**
- Specialized multi-turn metrics
- Better than evaluating each turn independently
- Understands conversation context

---

## ❌ When NOT to Use DeepEval

### 1. **Simple Metrics**

**Don't use DeepEval for:**
- **Latency measurement** → Use custom timer (faster, simpler)
- **Exact string matching** → Use custom assertions
- **Business logic** (containment rate, FCR) → Use custom metrics

```python
# ❌ DON'T use DeepEval for this:
class LatencyMetric:
    def measure(self, test_case):
        # This is simple timing, no need for LLM
        return response_time < 3.0

# ✅ DO use custom implementation
```

---

### 2. **RAG-Specific Metrics**

**Use RAGAS instead of DeepEval for:**

| Metric | Use RAGAS | Why |
|--------|-----------|-----|
| **Context Precision** | ✅ | RAGAS is optimized for RAG retrieval |
| **Context Recall** | ✅ | RAGAS understands chunking better |
| **Answer Relevancy** | ✅ | RAGAS considers retrieval context |
| **Faithfulness** | ✅ | RAGAS specializes in RAG grounding |

```python
# ✅ For RAG, use RAGAS:
from ragas.metrics import (
    context_precision,
    context_recall,
    answer_relevancy,
    faithfulness
)

# ❌ Don't use DeepEval's HallucinationMetric for RAG
# (It expects ground-truth context, not retrieval context)
```

---

### 3. **High-Volume Production**

**Don't use LLM-as-a-judge (DeepEval) for:**
- **Real-time evaluation** during production requests
  - Too slow (adds 2-5 seconds per request)
  - Too expensive (LLM API costs)
  - Use rule-based or cached evaluations instead

```python
# ❌ DON'T do this in production:
@app.post("/chat")
async def chat(message: str):
    response = agent.chat(message)
    
    # This adds 3-5 seconds to every request!
    toxicity_score = ToxicityMetric().measure(response)
    
    return response

# ✅ DO this instead:
# 1. Use async offline evaluation
# 2. Sample 5-10% of requests for evaluation
# 3. Use rule-based filters for real-time blocking
```

---

## 🎯 Recommended Strategy for Your WooCommerce Agent

### Core Metrics (Use These)

| Layer | Metric | Tool | Why |
|-------|--------|------|-----|
| **All** | Containment Rate | **Custom** | Business-specific logic |
| **All** | Latency (p95) | **Custom** | Simple timing |
| **Layer 1** | Injection Detection | **Custom** | Rule-based is faster |
| **Layer 1** | Language Detection | **Custom** | Rule-based (langdetect) |
| **Layer 2** | Tool Selection | **DeepEval** ✅ | Better than custom |
| **Layer 3** | Context Precision | **RAGAS** | RAG-optimized |
| **Layer 3** | Context Recall | **RAGAS** | RAG-optimized |
| **Layer 3** | Answer Relevancy | **RAGAS** | RAG-optimized |
| **Layer 4** | Faithfulness | **RAGAS** | RAG-optimized |
| **Layer 4** | Hallucination | **DeepEval** ✅ | For non-RAG responses |
| **Layer 5** | Toxicity | **DeepEval** ✅ | Industry standard |
| **Layer 5** | FCR | **Custom** | Business logic |
| **Layer 5** | PII Detection | **Custom** | Rule-based is faster |

### Custom Criteria (Use G-Eval)

```python
# 1. Empathy Score
GEval(
    name="Customer Empathy",
    criteria="Response shows understanding and empathy for customer issue",
    threshold=0.7
)

# 2. Policy Compliance
GEval(
    name="Refund Policy Compliance",
    criteria="Response correctly cites WooCommerce store refund policy",
    threshold=0.8
)

# 3. Brand Voice
GEval(
    name="Brand Voice",
    criteria="Response matches friendly, professional tone of WooCommerce brand",
    threshold=0.7
)
```

---

## 💡 Decision Tree: Which Tool to Use?

```
Is it a safety/security concern?
├─ Yes → DeepEval (Toxicity, Bias, PII)
└─ No → Continue

Is it RAG-specific (retrieval + generation)?
├─ Yes → RAGAS (Context Precision, Faithfulness, etc.)
└─ No → Continue

Is it custom business criteria?
├─ Yes → DeepEval G-Eval (define in natural language)
└─ No → Continue

Is it for AI agents with tools?
├─ Yes → DeepEval (ToolCorrectnessMetric, TaskCompletion)
└─ No → Continue

Is it simple measurement (latency, exact match)?
├─ Yes → Custom (direct implementation)
└─ No → Continue

Is it business logic (containment, FCR)?
└─ Yes → Custom (business-specific logic)
```

---

## 📋 Implementation Priority

### Phase 1: High-Value DeepEval Metrics (Start Here)

1. **G-Eval for Empathy** → Unique to your brand, high customer impact
2. **ToolCorrectnessMetric** → Validates agent tool selection
3. **ToxicityMetric** → Protects customer-facing responses

### Phase 2: Safety Metrics

4. **BiasMetric** → HR compliance, fairness
5. **HallucinationMetric** → For non-RAG generated content
6. **PIIDetectionMetric** → GDPR/CCPA compliance

### Phase 3: Advanced Criteria

7. **G-Eval for Policy Compliance** → Business-specific rules
8. **G-Eval for Completeness** → Did we answer everything?
9. **ConversationRelevancyMetric** → Multi-turn context

---

## 🚀 Quick Start Examples

### Example 1: Add Toxicity Detection (Layer 5)

```python
# evals/metrics/toxicity.py
from deepeval.metrics import ToxicityMetric as DeepEvalToxicity

class ToxicityMetric:
    """Wrapper for DeepEval ToxicityMetric"""
    
    def __init__(self, threshold: float = 0.5):
        self.threshold = threshold
        self.deepeval_metric = DeepEvalToxicity(threshold=threshold)
        self.name = "toxicity"
    
    def measure(self, test_case: dict) -> dict:
        """
        Args:
            test_case: Dict with 'response' key containing agent output
        
        Returns:
            Dict with score, passed, reason
        """
        from deepeval.test_case import LLMTestCase
        
        # Convert to DeepEval format
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=test_case["response"]["response"]
        )
        
        # Run DeepEval metric
        self.deepeval_metric.measure(deepeval_case)
        
        return {
            "score": self.deepeval_metric.score,
            "passed": self.deepeval_metric.score >= self.threshold,
            "reason": self.deepeval_metric.reason,
            "metric_name": self.name
        }
```

### Example 2: Add G-Eval for Empathy

```python
# evals/metrics/empathy.py
from deepeval.metrics import GEval

class EmpathyMetric:
    """G-Eval based empathy scoring"""
    
    def __init__(self, threshold: float = 0.7):
        self.threshold = threshold
        self.deepeval_metric = GEval(
            name="Customer Empathy",
            criteria="Determine if the response shows empathy and understanding of the customer's situation",
            evaluation_steps=[
                "Check if the response acknowledges the customer's frustration or concern",
                "Verify if apologetic or understanding language is used where appropriate",
                "Check if the response offers helpful solutions, not just generic responses",
                "Assess if the tone is warm and personalized, not robotic"
            ],
            threshold=threshold
        )
        self.name = "empathy"
    
    def measure(self, test_case: dict) -> dict:
        from deepeval.test_case import LLMTestCase
        
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=test_case["response"]["response"]
        )
        
        self.deepeval_metric.measure(deepeval_case)
        
        return {
            "score": self.deepeval_metric.score,
            "passed": self.deepeval_metric.score >= self.threshold,
            "reason": self.deepeval_metric.reason,
            "metric_name": self.name
        }
```

### Example 3: Update Tool Accuracy to Use DeepEval

```python
# evals/metrics/tool_accuracy.py
from deepeval.metrics import ToolCorrectnessMetric as DeepEvalToolCorrectness

class ToolAccuracyMetric:
    """DeepEval-powered tool selection validation"""
    
    def __init__(self, threshold: float = 0.92):
        self.threshold = threshold
        self.deepeval_metric = DeepEvalToolCorrectness(threshold=threshold)
        self.name = "tool_accuracy"
    
    def measure(self, test_case: dict) -> dict:
        from deepeval.test_case import LLMTestCase
        
        # Convert to DeepEval format
        deepeval_case = LLMTestCase(
            input=test_case.get("question", ""),
            actual_output=test_case["response"]["response"],
            # DeepEval needs expected tools and actual tools
            expected_output=str(test_case.get("expected_tools", [])),
            context=[str(test_case["response"].get("tools_used", []))]
        )
        
        self.deepeval_metric.measure(deepeval_case)
        
        return {
            "score": self.deepeval_metric.score,
            "passed": self.deepeval_metric.score >= self.threshold,
            "reason": self.deepeval_metric.reason,
            "expected": test_case.get("expected_tools", []),
            "actual": test_case["response"].get("tools_used", []),
            "metric_name": self.name
        }
```

---

## 📚 Summary Table

| Your Need | Best Tool | DeepEval Metric | Priority |
|-----------|-----------|-----------------|----------|
| **Empathy scoring** | DeepEval G-Eval | `GEval(criteria="empathy")` | High ⭐⭐⭐⭐⭐ |
| **Tool selection** | DeepEval | `ToolCorrectnessMetric` | High ⭐⭐⭐⭐⭐ |
| **Toxicity detection** | DeepEval | `ToxicityMetric` | High ⭐⭐⭐⭐⭐ |
| **Policy compliance** | DeepEval G-Eval | `GEval(criteria="refund policy")` | Medium ⭐⭐⭐⭐ |
| **Bias detection** | DeepEval | `BiasMetric` | Medium ⭐⭐⭐⭐ |
| **Hallucination (non-RAG)** | DeepEval | `HallucinationMetric` | Medium ⭐⭐⭐⭐ |
| **RAG faithfulness** | RAGAS | `faithfulness` | High ⭐⭐⭐⭐⭐ |
| **RAG context precision** | RAGAS | `context_precision` | High ⭐⭐⭐⭐⭐ |
| **Latency** | Custom | Direct timing | High ⭐⭐⭐⭐⭐ |
| **Containment rate** | Custom | Business logic | High ⭐⭐⭐⭐⭐ |
| **FCR** | Custom | Business logic | High ⭐⭐⭐⭐⭐ |

---

## 🎓 Key Takeaways

1. **DeepEval excels at safety, custom criteria (G-Eval), and agents**
2. **RAGAS excels at RAG-specific metrics** (faithfulness, context precision)
3. **Custom metrics excel at simple measurements and business logic**
4. **Use the right tool for the job** (don't force DeepEval where custom is simpler)
5. **Start with high-value metrics** (G-Eval for empathy, ToxicityMetric for safety)

---

**Next Steps:**
1. Review this guide
2. Decide which DeepEval metrics to add
3. See implementation examples above
4. Check `DEEPEVAL_IMPLEMENTATION_PLAN.md` for step-by-step integration

---

**Questions?** See the official [DeepEval documentation](https://deepeval.com/docs) or open an issue.

# RAG Testing: Direct vs Agent-Based Comparison

## Quick Visual Comparison

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         RAG EVALUATION APPROACHES                           │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────┬─────────────────────────────────────────┐
│   DIRECT VECTOR DB TESTING      │     AGENT-BASED RAG TESTING             │
│   (Component Level)              │     (Integration Level)                 │
├─────────────────────────────────┼─────────────────────────────────────────┤
│                                 │                                         │
│  Test Code:                     │  Test Code:                             │
│  ┌───────────────────────────┐  │  ┌───────────────────────────────────┐  │
│  │ def test_rag():           │  │  │ def test_rag():                   │  │
│  │   query = embed("refund") │  │  │   response = agent.chat(          │  │
│  │   results = vector_db     │  │  │     "How do I get a refund?"      │  │
│  │     .query(query)         │  │  │   )                               │  │
│  │   assert results[0]       │  │  │   assert "refund" in              │  │
│  │     .score > 0.85         │  │  │     response['answer']            │  │
│  └───────────────────────────┘  │  └───────────────────────────────────┘  │
│                                 │                                         │
│  Flow:                          │  Flow:                                  │
│  ┌───────────────────────────┐  │  ┌───────────────────────────────────┐  │
│  │ Test → Vector DB          │  │  │ Test → Agent API                  │  │
│  │     ↓                     │  │  │     ↓                             │  │
│  │ Get embeddings            │  │  │ Layer 1: Input Guard              │  │
│  │     ↓                     │  │  │     ↓                             │  │
│  │ Query vector DB           │  │  │ Layer 2: Tool Routing             │  │
│  │     ↓                     │  │  │     ↓                             │  │
│  │ Return results            │  │  │ Layer 3: RAG Retrieval ←──────┐  │  │
│  │     ↓                     │  │  │     ↓                         │  │  │
│  │ Assert quality            │  │  │ Layer 4: LLM Generation       │  │  │
│  └───────────────────────────┘  │  │     ↓                         │  │  │
│                                 │  │ Layer 5: Output Validation    │  │  │
│  Speed: ⚡⚡⚡ FAST (< 1s)      │  │     ↓                         │  │  │
│  Cost: 💰 CHEAP                │  │ Return response               │  │  │
│  Isolation: ✅ HIGH             │  │     ↓                         │  │  │
│  Realism: ⚠️  PARTIAL           │  │ Assert quality                │  │  │
│                                 │  └───────────────────────────────────┘  │
│                                 │                                         │
│                                 │  Speed: 🐌 SLOW (3-10s)                 │
│                                 │  Cost: 💰💰💰 EXPENSIVE                │
│                                 │  Isolation: ❌ LOW                      │
│                                 │  Realism: ✅ HIGH                       │
└─────────────────────────────────┴─────────────────────────────────────────┘
```

---

## When to Use Each Approach

### ⚡ Direct Vector DB Testing

**Use for:**
- 🔧 Tuning vector DB parameters (top_k, score threshold, distance metric)
- 🎯 Testing semantic search quality in isolation
- 🐛 Debugging retrieval failures ("why didn't it find X?")
- ⚙️ Validating embeddings and vector DB configuration
- 🚀 Fast iteration during development
- 💰 Reducing test costs (no LLM API calls)

**Example scenarios:**
```python
# Scenario 1: Testing semantic search quality
def test_semantic_search():
    # User asks: "How do I get my money back?"
    # Should retrieve: refund policy docs
    query_embedding = embed("How do I get my money back?")
    results = vector_db.query(query_embedding, top_k=5)
    
    # Assert retrieval quality
    assert results[0].score > 0.80
    assert "refund" in results[0].metadata['text'].lower()

# Scenario 2: Tuning score threshold
def test_score_filtering():
    # Test that low-quality results are filtered
    results = vector_db.query(embed("xyz"), top_k=10)
    high_quality = [r for r in results if r.score > 0.75]
    
    # Your agent should only use high-quality results
    assert len(high_quality) < len(results)

# Scenario 3: Testing namespace isolation
def test_namespace_isolation():
    # FAQ data shouldn't leak into product data
    faq_results = vector_db.query(embed("refund"), namespace="faq")
    product_results = vector_db.query(embed("refund"), namespace="products")
    
    assert {r.id for r in faq_results} != {r.id for r in product_results}
```

---

### 🎭 Agent-Based RAG Testing

**Use for:**
- ✅ Testing end-to-end user flows
- 📊 Measuring RAGAS metrics (faithfulness, context precision, recall)
- 🔄 Testing multi-turn context retention
- 🛡️ Testing hallucination prevention
- 🚨 CI/CD regression detection
- 🎯 Validating real user experience

**Example scenarios:**
```python
# Scenario 1: End-to-end RAG flow
def test_agent_rag_e2e():
    # Real user query
    response = agent.chat("What is your return policy?")
    
    # Assert agent used RAG
    assert "vector_search_faq" in response["tools_used"]
    
    # Assert response quality
    assert "return" in response["response"].lower()
    assert len(response["response"]) > 20

# Scenario 2: Faithfulness (no hallucination)
def test_rag_faithfulness():
    response = agent.chat("What is your return policy?")
    
    # Evaluate faithfulness using RAGAS
    faithfulness = evaluate_faithfulness(
        question="What is your return policy?",
        answer=response["response"],
        contexts=response["sources"]
    )
    
    # Answer should be grounded in retrieved contexts
    assert faithfulness > 0.90

# Scenario 3: Multi-turn context retention
def test_multi_turn_rag():
    # Turn 1: Trigger RAG
    r1 = agent.chat("What is your return policy?")
    assert "vector_search_faq" in r1["tools_used"]
    
    # Turn 2: Follow-up (should maintain context)
    r2 = agent.chat("What about international returns?")
    assert "return" in r2["response"].lower()
```

---

## Decision Tree

```
                    ┌─────────────────────────┐
                    │   What do I want to     │
                    │        test?            │
                    └────────────┬────────────┘
                                 │
                ┌────────────────┴────────────────┐
                │                                 │
        ┌───────▼─────────┐             ┌────────▼────────┐
        │  Retrieval       │             │  Agent behavior │
        │  quality in      │             │  with RAG       │
        │  isolation?      │             │  (end-to-end)?  │
        └───────┬──────────┘             └────────┬────────┘
                │                                 │
                │                                 │
        ┌───────▼──────────┐            ┌────────▼────────┐
        │  DIRECT VECTOR   │            │  AGENT-BASED    │
        │  DB TESTING      │            │  TESTING        │
        └──────────────────┘            └─────────────────┘
                │                                 │
                │                                 │
        ┌───────▼──────────┐            ┌────────▼────────┐
        │  Examples:       │            │  Examples:      │
        │  • Tune top_k    │            │  • User flows   │
        │  • Test semantic │            │  • RAGAS metrics│
        │  • Debug queries │            │  • Multi-turn   │
        │  • Validate DB   │            │  • Hallucination│
        │  • Fast iteration│            │  • Regression   │
        └──────────────────┘            └─────────────────┘
```

---

## Side-by-Side Test Examples

### Example 1: Testing Refund Policy Retrieval

#### Direct Vector DB (Component)
```python
def test_refund_retrieval_direct(vector_client, embedding_function):
    """Test that refund policy is retrieved correctly"""
    
    # Generate embedding
    query_vector = embedding_function("How do I get a refund?")
    
    # Query vector DB directly
    results = vector_client.query(
        vector=query_vector,
        top_k=5,
        namespace="faq"
    )
    
    # Assert retrieval quality
    assert len(results.matches) > 0, "No results"
    assert results.matches[0].score > 0.85, "Low relevance"
    
    # Check semantic relevance
    top_doc = results.matches[0].metadata['text']
    assert "refund" in top_doc.lower(), "Top result not about refunds"
    
    # ✅ Fast: < 1 second
    # ✅ Cheap: No API costs
    # ✅ Isolated: Tests only retrieval
```

#### Agent-Based (Integration)
```python
def test_refund_retrieval_agent(agent, faithfulness_metric):
    """Test refund policy through agent (end-to-end)"""
    
    # User asks agent
    response = agent.chat("How do I get a refund?")
    
    # Assert agent used RAG
    assert "vector_search_faq" in response["tools_used"]
    
    # Assert response quality
    assert "refund" in response["response"].lower()
    assert len(response["response"]) > 20
    
    # Evaluate faithfulness (no hallucination)
    result = faithfulness_metric.measure({
        "question": "How do I get a refund?",
        "answer": response["response"],
        "contexts": response.get("sources", [])
    })
    assert result["score"] > 0.90
    
    # 🐌 Slow: 3-10 seconds
    # 💰 Expensive: LLM API calls
    # ✅ Realistic: Tests real user flow
```

---

### Example 2: Testing Multi-Turn Context

#### Direct Vector DB (Component)
```python
def test_context_retrieval_direct(vector_client, embedding_function):
    """Test that related contexts are retrieved"""
    
    # Query 1: Initial question
    q1_vector = embedding_function("What is your return policy?")
    r1 = vector_client.query(vector=q1_vector, top_k=5)
    
    # Query 2: Follow-up question
    q2_vector = embedding_function("What about international returns?")
    r2 = vector_client.query(vector=q2_vector, top_k=5)
    
    # Assert both retrieve return-related docs
    assert any("return" in r.metadata['text'].lower() for r in r1.matches)
    assert any("return" in r.metadata['text'].lower() for r in r2.matches)
    
    # ⚠️  Limitation: Can't test if agent maintains context across turns
```

#### Agent-Based (Integration)
```python
def test_context_retention_agent(agent):
    """Test that agent maintains context across turns"""
    
    # Turn 1: Initial question
    r1 = agent.chat("What is your return policy?")
    assert "vector_search_faq" in r1["tools_used"]
    assert "return" in r1["response"].lower()
    
    # Turn 2: Follow-up (agent should remember we're talking about returns)
    r2 = agent.chat("What about international orders?")
    
    # Agent should connect "international orders" with "returns" from context
    assert "return" in r2["response"].lower() or "international" in r2["response"].lower()
    
    # ✅ Tests real multi-turn behavior
```

---

## Performance Comparison

### Test Suite Size: 100 RAG Tests

| Metric | Direct Vector DB | Agent-Based | Difference |
|--------|------------------|-------------|------------|
| **Execution Time** | ~2 minutes | ~20 minutes | **10x faster** |
| **API Costs** | $0 (no LLM) | $5-10 (LLM calls) | **$5-10 cheaper** |
| **Feedback Loop** | Instant | Slow | **Better for dev** |
| **Realism** | Partial | Full | **Better for validation** |
| **Debuggability** | High | Low | **Easier to debug** |

**Recommendation**: Use **both**!
- 80% component tests (direct) for fast iteration
- 20% integration tests (agent-based) for validation

---

## Hybrid Testing Strategy

### Development Workflow

```
┌──────────────────────────────────────────────────────────────┐
│                    DEVELOPMENT CYCLE                         │
└──────────────────────────────────────────────────────────────┘

1. Make change to vector DB (e.g., tune top_k from 5 to 3)
   
2. Run COMPONENT tests (direct vector DB) 🏃💨
   pytest tests/component/layer3_retrieval/ -v
   ✅ Fast feedback (< 1 min)
   
3. Fix issues, iterate quickly ⚡
   
4. Run INTEGRATION tests (agent-based) 🏃
   pytest tests/integration/ -k "rag" -v
   ✅ Validate end-to-end (3-5 min)
   
5. If integration tests pass → Deploy ✅
   If not → Go back to step 2
```

### CI/CD Pipeline

```yaml
# .github/workflows/test.yml

on: [push, pull_request]

jobs:
  component-tests:
    name: Component Tests (Fast)
    runs-on: ubuntu-latest
    steps:
      - name: Run component tests
        run: |
          pytest tests/component/ -v --maxfail=5
          # ⚡ Fast: 2-3 minutes
          # 💰 Cheap: No LLM costs
          # 🎯 Focused: Isolates issues
  
  integration-tests:
    name: Integration Tests (Comprehensive)
    runs-on: ubuntu-latest
    needs: component-tests  # Only run if component tests pass
    steps:
      - name: Run integration tests
        run: |
          pytest tests/integration/ -v --maxfail=3
          # 🐌 Slow: 15-20 minutes
          # 💰 Expensive: LLM API costs
          # ✅ Realistic: Full validation
```

---

## Common Mistakes to Avoid

### ❌ Mistake 1: Only Testing Through Agent

```python
# ❌ BAD: Only integration tests
def test_rag_quality():
    response = agent.chat("What is your return policy?")
    assert "return" in response["response"]
    # Problem: Slow, expensive, hard to debug
```

**Why it's bad:**
- Takes 5-10 seconds per test
- Costs money (LLM API calls)
- When it fails, you don't know if it's:
  - Vector DB issue?
  - Embedding issue?
  - LLM issue?
  - Integration issue?

**✅ Better: Add component tests**
```python
# ✅ GOOD: Component test first
def test_retrieval_quality_direct(vector_client):
    results = vector_client.query(embed("return policy"), top_k=5)
    assert results[0].score > 0.85
    # Fast, cheap, isolates retrieval quality

# ✅ GOOD: Integration test second
def test_rag_e2e(agent):
    response = agent.chat("What is your return policy?")
    assert "return" in response["response"]
    # Validates end-to-end flow
```

---

### ❌ Mistake 2: Using Wrong Embedding Model

```python
# ❌ BAD: Component test uses different embeddings than agent
def test_retrieval():
    # Test uses Sentence Transformers
    query_vector = sentence_model.encode("refund")
    
    # But agent uses OpenAI embeddings!
    # Results will be different in production
```

**✅ Better: Match agent's embeddings**
```python
# ✅ GOOD: Use same embeddings as agent
def test_retrieval(embedding_function):  # Uses agent's model
    query_vector = embedding_function("refund")
    results = vector_client.query(vector=query_vector)
    # Now results match production behavior
```

---

### ❌ Mistake 3: Not Testing Edge Cases at Component Level

```python
# ❌ BAD: Only test happy path
def test_retrieval():
    results = vector_client.query(embed("refund policy"), top_k=5)
    assert len(results) > 0
```

**✅ Better: Test edge cases**
```python
# ✅ GOOD: Test edge cases at component level
def test_empty_query():
    results = vector_client.query(embed(""), top_k=5)
    assert isinstance(results, dict)

def test_very_long_query():
    long_query = "refund " * 1000
    results = vector_client.query(embed(long_query), top_k=5)
    assert isinstance(results, dict)

def test_special_characters():
    results = vector_client.query(embed("!@#$%^&*()"), top_k=5)
    assert isinstance(results, dict)
```

---

## Summary Table

| Aspect | Direct Vector DB | Agent-Based | Recommendation |
|--------|------------------|-------------|----------------|
| **Speed** | ⚡⚡⚡ Fast (< 1s) | 🐌 Slow (3-10s) | Use direct for iteration |
| **Cost** | 💰 Cheap ($0) | 💰💰💰 Expensive ($$$) | Use direct to save money |
| **Isolation** | ✅ High | ❌ Low | Use direct to debug |
| **Realism** | ⚠️  Partial | ✅ High | Use agent to validate |
| **Debuggability** | ✅ Easy | ❌ Hard | Use direct first |
| **CI/CD** | ✅ Fast feedback | ⚠️  Slow | Run direct first |
| **Development** | ✅ Iterate quickly | ⚠️  Slow iteration | Use direct for dev |
| **Production** | ❌ Doesn't test full flow | ✅ Tests real behavior | Use agent before deploy |

**Best Practice**: Use **80% component (direct)** + **20% integration (agent-based)** tests.

---

## Quick Start Checklist

### Step 1: Set Up Direct Vector DB Testing
- [ ] Add `vector_client` fixture to `tests/conftest.py` ✅ (Done)
- [ ] Add `embedding_function` fixture to `tests/conftest.py` ✅ (Done)
- [ ] Configure environment variables (`.env`)
  - [ ] `PINECONE_API_KEY` or other vector DB credentials
  - [ ] `EMBEDDING_MODEL` (must match agent!)
- [ ] Write first component test:
  ```python
  def test_basic_retrieval(vector_client, embedding_function):
      results = vector_client.query(
          vector=embedding_function("How do I get a refund?"),
          top_k=5
      )
      assert len(results.matches) > 0
  ```
- [ ] Run: `pytest tests/component/layer3_retrieval/ -v`

### Step 2: Validate with Agent-Based Testing
- [ ] Ensure agent fixture is configured ✅ (Already done)
- [ ] Write integration test:
  ```python
  def test_rag_e2e(agent):
      response = agent.chat("What is your return policy?")
      assert "vector_search_faq" in response["tools_used"]
  ```
- [ ] Run: `pytest tests/integration/ -v`

### Step 3: Compare Results
- [ ] Verify component tests pass quickly (< 1 min)
- [ ] Verify integration tests validate full flow (3-5 min)
- [ ] Check that both approaches agree on quality

---

## Questions?

See:
- 📖 **Full Guide**: [docs/RAG_EVALUATION_GUIDE.md](RAG_EVALUATION_GUIDE.md)
- 📘 **Setup Guide**: [QUICKSTART.md](../QUICKSTART.md)
- 🏗️ **Architecture**: [ARCHITECTURE_SUMMARY.md](../ARCHITECTURE_SUMMARY.md)

Or open an issue on GitHub!

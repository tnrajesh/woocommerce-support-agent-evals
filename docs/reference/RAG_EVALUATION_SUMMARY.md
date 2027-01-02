# RAG Evaluation Strategy Summary

## Quick Answer: How to Evaluate RAG?

**Use BOTH approaches:**

1. **Direct Vector DB Testing (Component Level)** - Fast, isolated, for debugging
2. **Agent-Based Testing (Integration Level)** - Realistic, end-to-end validation

---

## Two Complementary Approaches

### 1. Direct Vector DB Testing (Component Level) ⚡

**What**: Call vector database directly, bypassing agent

**Code Example**:
```python
def test_faq_retrieval_direct(vector_client, embedding_function):
    # Direct call to vector DB
    query_vector = embedding_function("How do I process a refund?")
    results = vector_client.query(vector=query_vector, top_k=5)
    
    # Test retrieval quality
    assert results[0].score > 0.85
    assert "refund" in results[0].metadata['text']
```

**When to Use**:
- ⚡ Tuning vector DB parameters (top_k, score threshold)
- 🎯 Testing semantic search quality
- 🐛 Debugging retrieval issues
- 🔧 Fast iteration during development
- 💰 Reducing test costs (no LLM API calls)

**Pros**: Fast (< 1s), Cheap ($0), Easy to debug
**Cons**: Doesn't test full user flow

---

### 2. Agent-Based RAG Testing (Integration Level) 🎭

**What**: Call agent API, which internally uses vector DB

**Code Example**:
```python
def test_faq_via_agent(agent, faithfulness_metric):
    # Call agent (uses RAG internally)
    response = agent.chat("How do I process a refund?")
    
    # Test end-to-end quality
    assert "vector_search_faq" in response["tools_used"]
    assert "refund" in response["response"]
    
    # Evaluate faithfulness
    result = faithfulness_metric.measure({
        "question": "How do I process a refund?",
        "answer": response["response"],
        "contexts": response["sources"]
    })
    assert result["score"] > 0.90
```

**When to Use**:
- ✅ Testing real user flows
- 📊 Measuring RAGAS metrics (faithfulness, context precision)
- 🔄 Testing multi-turn conversations
- 🛡️ Validating hallucination prevention
- 🚨 CI/CD regression detection

**Pros**: Realistic, Tests full flow, Catches integration issues
**Cons**: Slow (3-10s), Expensive (LLM costs)

---

## Your Framework Setup

### Component Tests (Direct Vector DB)
```
tests/component/layer3_retrieval/test_faq_search.py
├── TestDirectVectorDBRetrieval       ← Direct vector DB tests
│   ├── test_direct_faq_retrieval_refunds()
│   ├── test_direct_faq_retrieval_shipping()
│   ├── test_direct_retrieval_score_threshold()
│   └── test_direct_retrieval_namespace_isolation()
```

### Integration Tests (Agent-Based)
```
tests/integration/
├── test_core_tasks.py                ← Agent-based RAG tests
├── test_multi_turn.py
└── test_edge_cases.py
```

### Fixtures (Already Configured)
```
tests/conftest.py
├── vector_client()          ← Direct vector DB access
├── embedding_function()     ← Embeddings (matches agent)
└── agent()                  ← Agent fixture for integration tests
```

---

## Quick Start Guide

### Step 1: Configure Environment

Add to `.env`:
```bash
# Vector DB (choose one that matches your agent)
PINECONE_API_KEY=your_key_here
PINECONE_INDEX_NAME=woocommerce-faq

# Embeddings (must match your agent's model!)
OPENAI_API_KEY=your_key_here
EMBEDDING_MODEL=text-embedding-3-small

# Agent API (already configured)
AGENT_BASE_URL=https://your-agent.run.app
```

### Step 2: Run Component Tests (Direct Vector DB)

```bash
# Fast, isolated RAG tests
pytest tests/component/layer3_retrieval/ -v

# Expected output:
# ✅ test_direct_faq_retrieval_refunds PASSED (0.5s)
# ✅ test_direct_faq_retrieval_shipping PASSED (0.4s)
# ✅ test_direct_retrieval_score_threshold PASSED (0.6s)
# 
# Total: 12 tests in 8 seconds
```

### Step 3: Run Integration Tests (Agent-Based)

```bash
# End-to-end RAG validation
pytest tests/integration/ -k "faq or rag" -v

# Expected output:
# ✅ test_agent_uses_faq_for_policy_questions PASSED (3.2s)
# ✅ test_agent_faq_returns_relevant_answer PASSED (2.8s)
# ✅ test_agent_faq_faithfulness PASSED (4.1s)
# 
# Total: 20 tests in 65 seconds
```

---

## Decision Matrix

| Your Goal | Use This Approach | Reason |
|-----------|-------------------|--------|
| Tune top_k parameter | **Direct Vector DB** | Fast iteration |
| Test semantic search | **Direct Vector DB** | Isolates retrieval |
| Debug "why didn't it find X?" | **Direct Vector DB** | Easy to debug |
| Test user journey | **Agent-Based** | Real experience |
| Measure faithfulness | **Agent-Based** | Needs full flow |
| Test multi-turn context | **Agent-Based** | Needs stateful agent |
| CI/CD regression check | **Both** | Fast + Comprehensive |
| Local development | **Direct first, Agent second** | Speed + Validation |

---

## What's Already Implemented ✅

### In Your Framework:

1. ✅ **Agent-based integration tests** - Already working!
   - `tests/integration/test_core_tasks.py`
   - `tests/integration/test_multi_turn.py`
   - Tests agent's RAG behavior end-to-end

2. ✅ **Component test structure** - Updated!
   - `tests/component/layer3_retrieval/test_faq_search.py`
   - Includes direct vector DB test examples
   - Ready to use once you configure vector DB

3. ✅ **Fixtures configured** - Ready to use!
   - `vector_client()` - Direct vector DB access
   - `embedding_function()` - Matches agent's embeddings
   - `agent()` - For integration tests

4. ✅ **Documentation** - Complete!
   - `docs/RAG_EVALUATION_GUIDE.md` - Full implementation guide
   - `docs/RAG_TESTING_COMPARISON.md` - Visual comparison
   - `RAG_EVALUATION_SUMMARY.md` - This document

---

## Next Steps

### To Enable Direct Vector DB Testing:

1. **Configure your vector DB** in `.env`:
   ```bash
   # For Pinecone
   PINECONE_API_KEY=your_key
   PINECONE_INDEX_NAME=woocommerce-faq
   
   # For Chroma
   # CHROMA_HOST=localhost
   # CHROMA_PORT=8000
   
   # For Weaviate
   # WEAVIATE_URL=http://localhost:8080
   ```

2. **Configure embeddings** (must match agent!):
   ```bash
   # OpenAI (recommended)
   OPENAI_API_KEY=your_key
   EMBEDDING_MODEL=text-embedding-3-small
   
   # Or Sentence Transformers (local, free)
   # USE_SENTENCE_TRANSFORMERS=true
   # SENTENCE_TRANSFORMER_MODEL=all-MiniLM-L6-v2
   ```

3. **Run component tests**:
   ```bash
   pytest tests/component/layer3_retrieval/ -v
   ```

4. **If tests are skipped**, check:
   - Vector DB credentials are set
   - Embedding model is configured
   - Vector DB is accessible (try connecting manually)

---

## Performance Comparison

### 100 RAG Tests

| Approach | Time | Cost | Debuggability | Realism |
|----------|------|------|---------------|---------|
| **Direct Vector DB** | 2 min | $0 | ✅ High | ⚠️  Partial |
| **Agent-Based** | 20 min | $5-10 | ❌ Low | ✅ High |
| **Hybrid (80/20)** | 5 min | $1-2 | ✅ High | ✅ High |

**Recommendation**: Use **80% component** + **20% integration** tests

---

## Common Questions

### Q: Which approach is better?

**A**: Neither! Use **both**:
- Component tests (direct) for **fast iteration and debugging**
- Integration tests (agent) for **validation and regression detection**

---

### Q: My component tests are being skipped. Why?

**A**: Check your `.env` configuration:
1. Is `PINECONE_API_KEY` (or other vector DB key) set?
2. Is `OPENAI_API_KEY` (or other embedding key) set?
3. Can you connect to your vector DB manually?

Run this debug script:
```bash
python -c "
import os
print('PINECONE_API_KEY:', os.getenv('PINECONE_API_KEY')[:10] + '...' if os.getenv('PINECONE_API_KEY') else 'NOT SET')
print('OPENAI_API_KEY:', os.getenv('OPENAI_API_KEY')[:10] + '...' if os.getenv('OPENAI_API_KEY') else 'NOT SET')
"
```

---

### Q: Should component tests use the same embeddings as my agent?

**A**: **YES!** This is critical. If your agent uses OpenAI `text-embedding-3-small`, your component tests must use the same model. Otherwise, retrieval results won't match production.

Configure in `.env`:
```bash
EMBEDDING_MODEL=text-embedding-3-small  # Must match agent!
```

---

### Q: Can I test RAG without access to the vector DB?

**A**: For **component tests** (direct vector DB), you need access to the vector DB.

For **integration tests** (agent-based), you only need access to the agent API. The agent handles the vector DB internally.

If you don't have vector DB access:
- ✅ You can still run integration tests
- ❌ You'll skip component tests (they'll show as "skipped" in pytest)

---

### Q: How do I know if my agent uses RAG?

**A**: Check your agent's response. It should include:
- `tools_used` field containing `"vector_search_faq"` or similar
- `sources` field with retrieved contexts
- Or check agent logs for vector DB queries

Example response:
```json
{
  "response": "Our return policy allows...",
  "tools_used": ["vector_search_faq"],
  "sources": [
    {
      "content": "Return policy: 30 days...",
      "score": 0.92
    }
  ]
}
```

---

## Visual Summary

```
┌────────────────────────────────────────────────────────────────┐
│                    RAG EVALUATION STRATEGY                     │
└────────────────────────────────────────────────────────────────┘

Component Tests (Direct Vector DB)
┌──────────────────────────────┐
│  • Fast (< 1s per test)      │ ──→  Iteration & Debugging
│  • Cheap ($0)                │ ──→  Parameter Tuning
│  • Isolated (only retrieval) │ ──→  Semantic Search Quality
└──────────────────────────────┘

Integration Tests (Agent-Based)
┌──────────────────────────────┐
│  • Slow (3-10s per test)     │ ──→  Validation
│  • Expensive (LLM costs)     │ ──→  RAGAS Metrics
│  • Realistic (full flow)     │ ──→  Regression Detection
└──────────────────────────────┘

Use Both = Best Results! ✅
```

---

## Files to Review

### Documentation:
1. **[docs/RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md)** - Complete implementation guide
2. **[docs/RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md)** - Visual comparison with examples
3. **[RAG_EVALUATION_SUMMARY.md](RAG_EVALUATION_SUMMARY.md)** - This document (quick reference)

### Code:
1. **[tests/component/layer3_retrieval/test_faq_search.py](tests/component/layer3_retrieval/test_faq_search.py)** - Example component tests
2. **[tests/integration/test_core_tasks.py](tests/integration/test_core_tasks.py)** - Example integration tests
3. **[tests/conftest.py](tests/conftest.py)** - Fixtures for both approaches

### Configuration:
1. **[.env.example](.env.example)** - Environment variables
2. **[INDEX.md](INDEX.md)** - Documentation index (updated)

---

## Ready to Start?

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env and set your vector DB + embedding credentials

# 2. Install dependencies
poetry install

# 3. Run component tests (fast)
pytest tests/component/layer3_retrieval/ -v

# 4. Run integration tests (comprehensive)
pytest tests/integration/ -v

# 5. Run all tests
pytest tests/ -v
```

---

**Questions?** See the full guides:
- 📖 [RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md) - Detailed implementation
- 📊 [RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md) - Visual examples
- 🚀 [QUICKSTART.md](QUICKSTART.md) - General setup guide

**TL;DR**: Use **direct vector DB testing** for fast iteration, **agent-based testing** for validation. Your framework supports both! 🎉

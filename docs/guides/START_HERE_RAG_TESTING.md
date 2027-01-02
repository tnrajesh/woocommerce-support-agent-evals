# 🚀 Start Here: RAG Evaluation Guide

## Quick Answer

**Q: How do I evaluate RAG in my WooCommerce AI agent?**

**A: Use BOTH approaches:**

1. **Direct Vector DB Testing** (Component) → Fast debugging & tuning
2. **Agent-Based Testing** (Integration) → Real user validation

---

## 📖 Read These Docs (in order)

### 1️⃣ Start Here (Visual Introduction)
**[docs/RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md)**

What you'll learn:
- Visual diagrams comparing both approaches
- When to use each approach
- Side-by-side code examples
- Decision tree

**Time:** 10 minutes read

---

### 2️⃣ Implementation Guide
**[docs/RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md)**

What you'll learn:
- Step-by-step setup instructions
- Code examples for both approaches
- Metrics to measure
- Troubleshooting guide
- Best practices

**Time:** 20-30 minutes read

---

### 3️⃣ Quick Reference (TL;DR)
**[RAG_EVALUATION_SUMMARY.md](RAG_EVALUATION_SUMMARY.md)**

What you'll learn:
- Quick answers
- Common Q&A
- Configuration checklist
- Command reference

**Time:** 5 minutes read

---

## ⚡ Quick Start (5 minutes)

### Step 1: Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env and add:
# 1. Your vector DB credentials
PINECONE_API_KEY=your_key_here
PINECONE_INDEX_NAME=woocommerce-faq

# 2. Your embedding API key (must match agent's model!)
OPENAI_API_KEY=your_key_here
EMBEDDING_MODEL=text-embedding-3-small
```

### Step 2: Test Connection

```bash
# Verify agent is accessible
python test_agent_connection.py
```

### Step 3: Run Tests

```bash
# Component tests (fast, direct vector DB)
pytest tests/component/layer3_retrieval/ -v

# Integration tests (comprehensive, agent-based)
pytest tests/integration/ -v

# All tests
pytest tests/ -v
```

---

## 🎯 What's the Difference?

### Direct Vector DB (Component)
```python
# Tests retrieval quality in isolation
def test_faq_retrieval(vector_client, embedding_function):
    results = vector_client.query(
        vector=embedding_function("How do I get a refund?"),
        top_k=5
    )
    assert results[0].score > 0.85
    # ⚡ Fast: < 1 second
    # 💰 Cheap: $0
```

### Agent-Based (Integration)
```python
# Tests complete user flow
def test_faq_e2e(agent):
    response = agent.chat("How do I get a refund?")
    assert "vector_search_faq" in response["tools_used"]
    assert "refund" in response["response"]
    # 🐌 Slower: 3-10 seconds
    # 💰 Costs: LLM API
    # ✅ Realistic: Real user experience
```

---

## 📁 What Was Added?

### New Documentation (4 files)
- ✅ `docs/RAG_EVALUATION_GUIDE.md` - Complete implementation guide
- ✅ `docs/RAG_TESTING_COMPARISON.md` - Visual comparison
- ✅ `RAG_EVALUATION_SUMMARY.md` - Quick reference
- ✅ `CHANGES_RAG_EVALUATION.md` - Change log

### Updated Code (4 files)
- ✅ `tests/component/layer3_retrieval/test_faq_search.py` - Hybrid tests
- ✅ `tests/conftest.py` - New fixtures (vector_client, embedding_function)
- ✅ `.env.example` - RAG configuration
- ✅ `INDEX.md` - Documentation index

---

## 🎓 Learning Path

### For Beginners
1. Read: [RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md)
2. Try: Run existing integration tests
3. Configure: Add vector DB credentials
4. Try: Run component tests

### For Developers
1. Read: [RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md)
2. Study: `tests/component/layer3_retrieval/test_faq_search.py`
3. Implement: Write your first component test
4. Validate: Compare with integration tests

### For Architects
1. Read: [RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md)
2. Review: Performance comparison table
3. Decide: Test strategy (80/20 split recommended)
4. Plan: CI/CD integration

---

## 🔧 Configuration Checklist

Before running component tests:

- [ ] Vector DB configured
  - [ ] `PINECONE_API_KEY` set (or other vector DB)
  - [ ] `PINECONE_INDEX_NAME` set
  - [ ] Can connect to vector DB manually

- [ ] Embedding model configured
  - [ ] `OPENAI_API_KEY` set (or other provider)
  - [ ] `EMBEDDING_MODEL` matches agent's model
  - [ ] Model is the SAME as agent uses

- [ ] Agent configured (for integration tests)
  - [ ] `AGENT_BASE_URL` set
  - [ ] Agent is accessible
  - [ ] `test_agent_connection.py` passes

---

## 💡 Key Concepts

### 1. Hybrid Testing = Best Results
Use **80% component** + **20% integration** tests:
- Component tests for fast iteration
- Integration tests for validation

### 2. Embedding Matching is Critical
Component tests MUST use same embeddings as agent:
```bash
# WRONG: Tests use different model than agent
EMBEDDING_MODEL=text-embedding-ada-002
# Agent uses: text-embedding-3-small

# RIGHT: Tests use same model as agent
EMBEDDING_MODEL=text-embedding-3-small  # ✅ Matches agent
```

### 3. Graceful Degradation
Tests skip if dependencies unavailable:
```bash
# Vector DB not configured
pytest tests/component/layer3_retrieval/ -v
# Output: "skipped - No vector DB configured"
# (Integration tests still work!)
```

---

## 🚨 Troubleshooting

### Component Tests Skipped?

**Symptom:**
```
tests/component/layer3_retrieval/test_faq_search.py::test_direct_faq_retrieval SKIPPED
```

**Solution:**
1. Check `.env` has vector DB credentials
2. Verify `PINECONE_API_KEY` (or other) is set
3. Test connection manually

### Integration Tests Failing?

**Symptom:**
```
AssertionError: 'vector_search_faq' not in tools_used
```

**Solution:**
1. Check agent is running: `python test_agent_connection.py`
2. Verify agent uses RAG (check response format)
3. Check agent logs for errors

### Low Retrieval Scores?

**Symptom:**
```
AssertionError: Low relevance score: 0.42
```

**Solution:**
1. Verify embeddings match agent's model
2. Check vector DB has data indexed
3. Test query manually in vector DB UI
4. Adjust score threshold if needed

---

## 📊 Success Metrics

After setup, you should see:

### Component Tests
```bash
pytest tests/component/layer3_retrieval/ -v

# Expected:
# ✅ 12+ tests pass
# ⚡ < 10 seconds total
# 💰 $0 cost
```

### Integration Tests
```bash
pytest tests/integration/ -v

# Expected:
# ✅ 80+ tests pass
# 🐌 3-5 minutes total
# 💰 API costs apply
```

---

## 🎯 Next Steps

1. **Read the docs** (start with RAG_TESTING_COMPARISON.md)
2. **Configure .env** (add vector DB + embedding credentials)
3. **Run tests** (component first, then integration)
4. **Review results** (check coverage and metrics)
5. **Iterate** (use component tests to tune, integration to validate)

---

## 📚 All Documentation

| File | Purpose | Time |
|------|---------|------|
| **[RAG_TESTING_COMPARISON.md](docs/RAG_TESTING_COMPARISON.md)** | Visual intro | 10 min |
| **[RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md)** | Complete guide | 30 min |
| **[RAG_EVALUATION_SUMMARY.md](RAG_EVALUATION_SUMMARY.md)** | Quick reference | 5 min |
| **[CHANGES_RAG_EVALUATION.md](CHANGES_RAG_EVALUATION.md)** | Change log | - |
| **[START_HERE_RAG_TESTING.md](START_HERE_RAG_TESTING.md)** | This file | 5 min |

---

## 🤝 Need Help?

1. Check the troubleshooting section in [RAG_EVALUATION_GUIDE.md](docs/RAG_EVALUATION_GUIDE.md)
2. Review example tests in `tests/component/layer3_retrieval/test_faq_search.py`
3. Check fixtures in `tests/conftest.py`
4. See [QUICKSTART.md](QUICKSTART.md) for general setup

---

## ✅ Summary

**Your framework now supports:**
- ✅ Direct vector DB testing (component level)
- ✅ Agent-based RAG testing (integration level)
- ✅ 3 vector DBs (Pinecone, Chroma, Weaviate)
- ✅ 3 embedding providers (OpenAI, Sentence Transformers, Cohere)
- ✅ Comprehensive documentation
- ✅ Ready-to-use fixtures
- ✅ Example tests

**Start testing:** Configure `.env` and run `pytest tests/component/layer3_retrieval/ -v`

---

🎉 **Happy testing!** Your RAG evaluation framework is ready to use.

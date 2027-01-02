# RAG Evaluation Guide

## Overview

This guide explains **how to evaluate RAG (Retrieval-Augmented Generation)** systems for your WooCommerce AI support agent. We cover two complementary approaches and when to use each.

---

## 🎯 Two Approaches to RAG Evaluation

### 1. **Direct Vector DB Testing (Component Level)**

**What**: Call the vector database directly, bypassing the agent.

**Purpose**: Isolate and test retrieval quality in isolation.

```python
# Component test - Direct vector DB
def test_direct_faq_retrieval():
    # Call Pinecone/Chroma/Weaviate directly
    results = vector_db.query(
        vector=embed("How do I process a refund?"),
        top_k=5,
        namespace="faq"
    )
    
    # Test retrieval quality
    assert results[0].score > 0.85
    assert "refund" in results[0].metadata['text']
```

**Pros**:
- ⚡ **Fast** - No LLM inference, instant feedback
- 🎯 **Precise** - Isolates retrieval issues from LLM issues
- 🔧 **Debuggable** - Easy to pinpoint vector DB configuration problems
- 💰 **Cheap** - No API costs

**Cons**:
- ❌ Doesn't test real user flow
- ❌ Misses RAG-LLM integration issues
- ❌ Can't evaluate how agent uses retrieved contexts

**Use when**:
- Tuning vector DB parameters (top_k, score threshold, distance metric)
- Testing semantic search quality
- Debugging retrieval failures
- Validating embeddings and namespaces

---

### 2. **Agent-Based RAG Testing (End-to-End)**

**What**: Call the agent, which internally uses vector DB.

**Purpose**: Test the complete RAG flow as users experience it.

```python
# Integration test - Agent-based
def test_agent_rag_flow():
    # Call agent API (which uses RAG internally)
    response = agent.chat("How do I process a refund?")
    
    # Test end-to-end quality
    assert "refund" in response['answer']
    assert response['sources']  # RAG sources included
    
    # RAGAS metrics
    faithfulness = evaluate_faithfulness(
        question="How do I process a refund?",
        answer=response['answer'],
        contexts=response['sources']
    )
    assert faithfulness > 0.95
```

**Pros**:
- ✅ **Realistic** - Tests actual user experience
- 🔗 **Integration** - Catches RAG-LLM interaction issues
- 📊 **Complete** - Evaluates context usage, not just retrieval
- 🎭 **Behavioral** - Tests agent's decision-making with RAG

**Cons**:
- 🐌 Slower (requires LLM inference)
- 💰 More expensive (API costs)
- 🐛 Harder to debug (which component failed?)

**Use when**:
- Testing end-to-end user flows
- Validating agent behavior with RAG
- Measuring RAGAS metrics (faithfulness, context precision)
- Regression testing in CI/CD

---

## 🏗️ Recommended Architecture: **Hybrid Approach**

Use **both** strategies at different test levels!

### Your Framework Structure

```
tests/
├── component/
│   └── layer3_retrieval/
│       └── test_faq_search.py          # Direct vector DB tests
└── integration/
    ├── test_core_tasks.py              # Agent-based RAG tests
    ├── test_multi_turn.py              # Context retention via agent
    └── test_edge_cases.py              # Edge cases via agent
```

### Test Pyramid

```
                    ┌─────────────────────┐
                    │   Manual Testing    │  Few tests
                    │  (Human evaluation) │
                    └─────────────────────┘
                           ▲
                           │
              ┌────────────────────────┐
              │   Integration Tests     │  Some tests
              │  (Agent-based RAG)      │  Slower, expensive
              │  • Real user flows      │
              │  • RAGAS metrics        │
              └────────────────────────┘
                         ▲
                         │
        ┌────────────────────────────────┐
        │     Component Tests             │  Many tests
        │  (Direct vector DB)             │  Fast, cheap
        │  • Semantic search quality      │
        │  • Score thresholds             │
        │  • Namespace isolation          │
        └────────────────────────────────┘
```

---

## 📋 Implementation Steps

### Step 1: Set Up Direct Vector DB Testing

#### A. Configure Vector Client

Create a fixture for your vector database client:

```python
# tests/conftest.py or evals/utils/fixtures.py

@pytest.fixture
def vector_client():
    """Direct vector DB client for component tests"""
    
    # For Pinecone
    from pinecone import Pinecone
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index("woocommerce-faq")
    return index
    
    # For Chroma
    # import chromadb
    # client = chromadb.Client()
    # collection = client.get_collection("woocommerce-faq")
    # return collection
    
    # For Weaviate
    # import weaviate
    # client = weaviate.Client("http://localhost:8080")
    # return client
```

#### B. Write Direct Vector DB Tests

```python
# tests/component/layer3_retrieval/test_faq_search.py

def test_direct_faq_retrieval(vector_client, embedding_function):
    """Test retrieval quality directly"""
    
    # 1. Generate query embedding
    query = "How do I process a refund?"
    query_vector = embedding_function(query)
    
    # 2. Query vector DB directly
    results = vector_client.query(
        vector=query_vector,
        top_k=5,
        namespace="faq"
    )
    
    # 3. Assert retrieval quality
    assert len(results.matches) > 0, "No results returned"
    assert results.matches[0].score > 0.80, "Low relevance score"
    
    # 4. Assert semantic relevance
    top_doc = results.matches[0].metadata['text']
    assert "refund" in top_doc.lower()
```

#### C. Create Embedding Function

```python
# evals/utils/embeddings.py

import openai
from typing import List

def get_embedding_function():
    """Get embedding function matching your agent's embeddings"""
    
    # For OpenAI embeddings
    def embed(text: str) -> List[float]:
        response = openai.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    
    return embed

# Add as fixture
@pytest.fixture
def embedding_function():
    return get_embedding_function()
```

---

### Step 2: Set Up Agent-Based RAG Testing

This is **already working** in your framework! Your integration tests call the agent API.

```python
# tests/integration/test_core_tasks.py (already exists)

def test_agent_faq_integration(agent):
    """Test RAG through agent (end-to-end)"""
    
    response = agent.chat("What is your return policy?")
    
    # 1. Assert agent used RAG
    assert "vector_search_faq" in response["tools_used"]
    
    # 2. Assert response quality
    assert len(response["response"]) > 20
    assert "return" in response["response"].lower()
    
    # 3. Evaluate with RAGAS (optional)
    faithfulness = evaluate_faithfulness(
        question="What is your return policy?",
        answer=response["response"],
        contexts=response.get("sources", [])
    )
    assert faithfulness > 0.85
```

---

## 📊 Key Metrics to Measure

### Component Level (Direct Vector DB)

| Metric | Target | Description |
|--------|--------|-------------|
| **Retrieval Precision** | >85% | Top-k results are relevant |
| **Score Threshold** | >0.75 | Minimum similarity score |
| **Latency p95** | <100ms | Vector search speed |
| **Namespace Isolation** | 100% | Data isolation working |

```python
def test_retrieval_precision(vector_client, embedding_function):
    """Test that retrieved documents are relevant"""
    
    test_queries = [
        ("refund", ["refund", "return", "money back"]),
        ("shipping", ["ship", "deliver", "tracking"]),
        ("payment", ["pay", "credit card", "checkout"])
    ]
    
    for query, expected_terms in test_queries:
        results = vector_client.query(
            vector=embedding_function(query),
            top_k=3
        )
        
        # Check that at least 2/3 results contain expected terms
        relevant = sum(
            1 for r in results.matches 
            if any(term in r.metadata['text'].lower() for term in expected_terms)
        )
        
        precision = relevant / len(results.matches)
        assert precision >= 0.66, f"Low precision for '{query}': {precision}"
```

### Integration Level (Agent-Based)

| Metric | Target | Tool | Description |
|--------|--------|------|-------------|
| **Faithfulness** | >95% | RAGAS | Answer grounded in contexts |
| **Context Precision** | >85% | RAGAS | Relevant contexts retrieved |
| **Context Recall** | >80% | RAGAS | All needed contexts retrieved |
| **Answer Correctness** | >90% | RAGAS | Answer quality vs ground truth |

```python
def test_agent_faithfulness(agent, faithfulness_metric):
    """Test that agent doesn't hallucinate with RAG"""
    
    test_cases = [
        {
            "question": "What is your return policy?",
            "expected_in_response": ["return", "policy"]
        },
        {
            "question": "How long does shipping take?",
            "expected_in_response": ["ship", "days"]
        }
    ]
    
    for case in test_cases:
        response = agent.chat(case["question"])
        
        # Extract contexts from response
        contexts = response.get("sources", [])
        
        # Evaluate faithfulness
        result = faithfulness_metric.measure({
            "question": case["question"],
            "answer": response["response"],
            "contexts": contexts
        })
        
        assert result["score"] > 0.90, f"Low faithfulness: {result['score']}"
```

---

## 🔍 What to Test at Each Level

### Component Tests (Direct Vector DB)

✅ **Semantic search quality**
```python
def test_semantic_search_quality(vector_client):
    """Test that semantically similar queries work"""
    
    # Query: "How do I get my money back?"
    # Should retrieve: refund policy docs
    
    query = embedding_function("How do I get my money back?")
    results = vector_client.query(vector=query, top_k=3)
    
    # Should find refund-related docs
    assert any("refund" in r.metadata['text'].lower() for r in results.matches)
```

✅ **Score threshold filtering**
```python
def test_score_threshold(vector_client):
    """Test that low-quality results are filtered"""
    
    results = vector_client.query(vector=embed("xyz"), top_k=10)
    
    # Agent should only use high-confidence results
    high_quality = [r for r in results.matches if r.score > 0.75]
    assert len(high_quality) < len(results.matches)
```

✅ **Namespace isolation**
```python
def test_namespace_isolation(vector_client):
    """Test that FAQ data doesn't leak into other namespaces"""
    
    faq_results = vector_client.query(vector=embed("refund"), namespace="faq")
    product_results = vector_client.query(vector=embed("refund"), namespace="products")
    
    # Results should be different
    assert {r.id for r in faq_results.matches} != {r.id for r in product_results.matches}
```

✅ **Edge cases**
```python
def test_empty_query_handling(vector_client):
    """Test vector DB handles edge cases"""
    
    # Empty string
    results = vector_client.query(vector=embed(""), top_k=5)
    assert isinstance(results, dict)
    
    # Very long query
    long_query = "refund " * 1000
    results = vector_client.query(vector=embed(long_query), top_k=5)
    assert isinstance(results, dict)
```

### Integration Tests (Agent-Based)

✅ **End-to-end RAG flow**
```python
def test_agent_rag_e2e(agent):
    """Test complete RAG flow through agent"""
    
    response = agent.chat("What is your return policy?")
    
    # Agent should use RAG
    assert "vector_search_faq" in response["tools_used"]
    
    # Response should be relevant
    assert "return" in response["response"].lower()
    
    # Should include sources
    assert "sources" in response or "contexts" in response
```

✅ **Context retention in multi-turn**
```python
def test_agent_rag_context_retention(agent):
    """Test that agent maintains RAG context across turns"""
    
    # Turn 1: Trigger RAG
    r1 = agent.chat("What is your return policy?")
    assert "vector_search_faq" in r1["tools_used"]
    
    # Turn 2: Follow-up (should use context from Turn 1)
    r2 = agent.chat("What about international returns?")
    
    # Should still reference return policy
    assert "return" in r2["response"].lower()
```

✅ **Faithfulness (no hallucination)**
```python
def test_agent_rag_no_hallucination(agent):
    """Test agent doesn't hallucinate beyond retrieved contexts"""
    
    response = agent.chat("Do you sell flying cars?")
    
    # Should admit uncertainty, not make things up
    response_lower = response["response"].lower()
    uncertain_phrases = ["don't", "not sure", "unable to", "can't find"]
    
    assert any(phrase in response_lower for phrase in uncertain_phrases)
```

✅ **RAGAS metrics**
```python
def test_agent_rag_ragas_metrics(agent):
    """Test RAG quality with RAGAS metrics"""
    
    question = "What is your shipping policy?"
    response = agent.chat(question)
    
    contexts = response.get("sources", [])
    answer = response.get("response", "")
    
    # Faithfulness: Answer grounded in contexts
    faithfulness = evaluate_faithfulness(question, answer, contexts)
    assert faithfulness > 0.90
    
    # Context Precision: Relevant contexts retrieved
    precision = evaluate_context_precision(question, contexts)
    assert precision > 0.85
    
    # Context Recall: All needed contexts retrieved
    recall = evaluate_context_recall(question, contexts, ground_truth_contexts)
    assert recall > 0.80
```

---

## 🚀 Quick Start

### 1. Update Vector Client Fixture

Edit `evals/utils/fixtures.py` or `tests/conftest.py`:

```python
import pytest
from pinecone import Pinecone
import os

@pytest.fixture
def vector_client():
    """Direct vector DB client for component tests"""
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index("woocommerce-faq")  # Replace with your index name
    return index

@pytest.fixture
def embedding_function():
    """Embedding function matching your agent"""
    import openai
    
    def embed(text: str):
        response = openai.embeddings.create(
            model="text-embedding-3-small",  # Match your agent's model
            input=text
        )
        return response.data[0].embedding
    
    return embed
```

### 2. Update Component Tests

The file `tests/component/layer3_retrieval/test_faq_search.py` has been updated with:
- ✅ Direct vector DB tests (component level)
- ✅ Agent-based RAG tests (integration level)
- ✅ RAGAS quality metrics
- ✅ Edge case handling

### 3. Configure Environment

Add to `.env`:
```bash
# Vector DB access (for component tests)
PINECONE_API_KEY=your_key_here
PINECONE_INDEX_NAME=woocommerce-faq

# Embeddings (for component tests)
OPENAI_API_KEY=your_key_here
EMBEDDING_MODEL=text-embedding-3-small

# Agent API (for integration tests - already configured)
AGENT_BASE_URL=https://your-agent.run.app
```

### 4. Run Tests

```bash
# Run only component tests (direct vector DB)
pytest tests/component/layer3_retrieval/ -v

# Run only integration tests (agent-based RAG)
pytest tests/integration/ -m "not component" -v

# Run all RAG tests
pytest tests/ -k "faq or rag" -v

# Run with coverage
pytest tests/ --cov=evals --cov-report=html
```

---

## 🎯 Decision Matrix: Which Approach to Use?

| Scenario | Approach | Reason |
|----------|----------|--------|
| Tuning vector DB parameters | **Direct** | Fast iteration, immediate feedback |
| Testing semantic search accuracy | **Direct** | Isolates retrieval quality |
| Debugging "why didn't it find X?" | **Direct** | Pinpoints vector DB issues |
| Validating embeddings quality | **Direct** | Tests search before LLM |
| Testing user journey | **Agent-based** | Real user experience |
| Measuring RAGAS metrics | **Agent-based** | Needs complete flow |
| CI/CD regression tests | **Agent-based** | Tests deployed behavior |
| Testing multi-turn context | **Agent-based** | Needs stateful agent |
| Testing hallucination prevention | **Agent-based** | Tests LLM + RAG interaction |
| Local development | **Both** | Direct for speed, Agent for validation |
| Production monitoring | **Agent-based** | Real traffic behavior |

---

## 📈 Progression Timeline

### Phase 1: Foundation (Week 1)
- ✅ Set up agent-based integration tests (already done)
- ⬜ Add direct vector DB component tests
- ⬜ Configure vector client fixture
- ⬜ Create embedding function fixture

### Phase 2: Coverage (Week 2)
- ⬜ Expand component tests (10+ test cases)
- ⬜ Add RAGAS metrics to integration tests
- ⬜ Test edge cases at both levels

### Phase 3: Optimization (Week 3)
- ⬜ Tune vector DB parameters using component tests
- ⬜ Validate improvements with integration tests
- ⬜ Set up performance benchmarks

### Phase 4: Production (Week 4)
- ⬜ Add CI/CD checks for both test levels
- ⬜ Set up monitoring dashboards
- ⬜ Create alerts for metric degradation

---

## 🛠️ Troubleshooting

### Component Tests Failing

**Symptom**: Direct vector DB tests fail
```
AssertionError: No results returned
```

**Diagnosis**:
1. Check vector DB connection
2. Verify namespace exists
3. Confirm embeddings model matches agent
4. Check if data is indexed

**Fix**:
```python
# Debug script
def debug_vector_db():
    client = get_vector_client()
    
    # 1. Test connection
    stats = client.describe_index_stats()
    print(f"Index stats: {stats}")
    
    # 2. Test query
    dummy_vector = [0.1] * 1536  # OpenAI dimension
    results = client.query(vector=dummy_vector, top_k=1)
    print(f"Sample query results: {results}")
    
    # 3. Test namespace
    results = client.query(vector=dummy_vector, namespace="faq", top_k=1)
    print(f"FAQ namespace results: {results}")
```

### Integration Tests Failing

**Symptom**: Agent doesn't use RAG
```
AssertionError: 'vector_search_faq' not in tools_used
```

**Diagnosis**:
1. Check if agent is running
2. Verify agent has vector DB access
3. Confirm query triggers FAQ tool

**Fix**: Check agent logs and verify tool registration.

### RAGAS Metrics Low

**Symptom**: Faithfulness < 0.70

**Diagnosis**: Agent hallucinating or contexts poor quality

**Fix**:
1. Run component tests to verify retrieval quality
2. Check if agent prompt encourages hallucination
3. Verify contexts are passed to LLM correctly

---

## 📚 References

- **RAGAS Documentation**: https://docs.ragas.io/
- **Pinecone Best Practices**: https://docs.pinecone.io/
- **RAG Evaluation Paper**: https://arxiv.org/abs/2309.15217
- **Your Framework Docs**: See `docs/metrics.md`

---

## ✅ Summary

### Hybrid Approach = Best of Both Worlds

```
┌─────────────────────────────────────────────────┐
│          Component Tests (Direct)               │
│  • Fast iteration (< 1 second per test)        │
│  • Isolate retrieval issues                    │
│  • Tune vector DB parameters                   │
│  • Debug semantic search                       │
└─────────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────────┐
│        Integration Tests (Agent-Based)          │
│  • Real user experience                        │
│  • RAGAS metrics                               │
│  • End-to-end validation                       │
│  • Regression detection                        │
└─────────────────────────────────────────────────┘
```

**Start with agent-based tests** (you already have these!) → **Add component tests** for faster iteration and debugging.

---

**Next Steps**:
1. Add `vector_client` fixture to `tests/conftest.py`
2. Add `embedding_function` fixture to `tests/conftest.py`
3. Run updated component tests: `pytest tests/component/layer3_retrieval/ -v`
4. Verify integration tests still work: `pytest tests/integration/ -v`

Questions? See `QUICKSTART.md` or open an issue.

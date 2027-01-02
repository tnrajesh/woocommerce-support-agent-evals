# WooCommerce AI Support Agent Evaluation - Portfolio Summary

## Project at a Glance

**Role**: AI Evaluation Engineer (Learning Project)  
**Duration**: [Your timeframe]  
**Tech Stack**: Python, PyTest, LangSmith, DeepEval, RAGAS, OpenAI GPT-4, Pinecone, Streamlit  
**Project Type**: Production-ready evaluation framework for deployed AI agent  
**Status**: ✅ Complete & Interview-Ready (v2.0 - Dashboard + Quality Gates)

---

## Problem Statement

How do you comprehensively evaluate a 5-layer AI support agent handling 10+ task types, multiple languages, and various store configurations - with confidence in accuracy, safety, and business impact?

---

## Solution

Built a **production-ready evaluation framework** with:

### 1. Comprehensive Test Coverage (1,500 Test Cases)
- 600 core support tasks (order status, refunds, FAQs, etc.)
- 300 multi-turn conversations
- 300 edge cases (ambiguous queries, missing info)
- 150 safety/guardrail scenarios
- 100 multilingual/multi-currency tests
- 50 store type variations

### 2. Hybrid Metrics Approach (12 Metrics)
**Custom Metrics (6)** - Domain-specific validation
- Containment rate, FCR, tool accuracy, latency
- Optimized for WooCommerce support workflows

**RAGAS Metrics (4)** - RAG-specific evaluation
- Context precision/recall, faithfulness, correctness
- Validates retrieval quality and grounding

**DeepEval Metrics (6)** - Safety & CX via G-Eval
- Toxicity, bias, hallucination detection
- Empathy, policy compliance, completeness
- Uses GPT-4 for natural language criteria

### 3. Dual RAG Evaluation Strategy
**Component Tests** (direct vector DB queries)
- Fast, isolated, catch 80% of retrieval issues
- Test similarity scores, metadata, chunk quality

**Integration Tests** (through agent)
- End-to-end validation with re-ranking
- Realistic context injection and prompt engineering

### 4. Full LangSmith Observability
**Evaluation Tracing** (this framework)
- Tracks metrics, experiments, monitoring
- Project: `woo-evals-test`

**Agent Tracing** (agent's internal ops)
- Tracks 5 layers, prompts, tool calls
- Project: `woo-support-agent`

**Linked via run_id** - No interference, complete visibility from both perspectives

### 5. Automated Quality Gates 🆕
**Go/No-Go Deployment Decisions**
- 12 default rules (3 blocker, 5 critical, 4 warning)
- Automated pass/fail based on metric thresholds
- CI/CD integration with exit codes
- JSON and text reports

**Severity Levels**:
- 🚨 BLOCKER: Must pass (safety, toxicity, bias)
- ⚠️ CRITICAL: Should pass (containment, FCR, hallucination)
- 💡 WARNING: Nice to have (latency, empathy)

### 6. Interactive Dashboard 🆕
**Streamlit Dashboard (7 Pages)** 🆕
- **Overview**: Executive summary with key metrics
- **Metrics Dashboard**: All 12 metrics with charts
- **Test Results**: Drill-down by category/layer
- **Coverage Matrix**: Layer × Failure Mode × Metric traceability 🆕
- **Quality Gates**: Go/No-Go decision visualization
- **LangSmith Integration**: Links to detailed traces
- **Export Reports**: Download JSON/HTML reports

**Deployment**: Streamlit Cloud (free), Docker, or cloud providers

### 7. Complete Traceability Matrix 🆕
**Layer × Failure Mode × Metric Mapping**
- 29 failure modes systematically identified across 5 layers
- Every test case mapped to specific failure modes and metrics
- 100% coverage validation with heat maps
- Gap analysis and business impact correlation
- Enables targeted debugging and optimization

**Example**: SQL injection tests (Layer 1) → map to Tool Accuracy, Containment, Policy Compliance → Interactive dashboard visualization 🆕

### 8. Data Generation Workflow 🆕
**Reproducible Test Data**
- Script-generated 1,500 test cases
- Version control friendly (no committed JSON)
- CI/CD compatible
- Documented generation process

### 9. CI/CD Ready
- GitHub Actions workflow
- Parallel test execution (pytest-xdist)
- Quality gates with exit codes
- Baseline regression detection
- Automated LangSmith uploads
- HTML reports with coverage
- Dashboard deployment (optional)

---

## Technical Highlights

### Architecture
```
┌─────────────────────────────────────────────┐
│   EVALUATION FRAMEWORK v2.0                 │
│   162+ tests (unit, component, integration) │
│   12 metrics (custom, RAGAS, DeepEval)      │
│   LangSmith tracing & experiments           │
│   Quality Gates + Dashboard 🆕              │
└──────────────┬──────────────────────────────┘
               │
               │ HTTP POST /chat
               ▼
┌─────────────────────────────────────────────┐
│   WOOCOMMERCE AI AGENT (GCP Cloud Run)      │
│   Layer 1-5 architecture                    │
│   LangSmith internal tracing                │
└─────────────────────────────────────────────┘
```

### Key Innovations

1. **Hybrid Metrics Strategy**
   - Custom for domain needs
   - RAGAS for RAG validation
   - DeepEval for safety/CX
   - Complete coverage without redundancy

2. **Dual RAG Testing**
   - Component tests: direct vector DB (fast, isolated)
   - Integration tests: through agent (realistic)
   - 80/20 split for optimal speed/confidence

3. **Linked Trace Architecture**
   - Evaluation traces metrics/experiments
   - Agent traces internal operations
   - Linked via run_id for debuggability
   - No interference - separate scopes

4. **G-Eval for Subjective Metrics**
   - Empathy: natural language criteria
   - Policy compliance: custom rubrics
   - Completeness: context-aware scoring
   - Uses GPT-4 as evaluator

5. **Automated Quality Gates** 🆕
   - 3-tier severity system (BLOCKER/CRITICAL/WARNING)
   - Exit code integration for CI/CD
   - Configurable thresholds per environment
   - Detailed failure reports with remediation guidance

6. **Interactive Stakeholder Dashboard** 🆕
   - 6-page Streamlit app (600+ lines)
   - Real-time metric visualization
   - Quality gate status dashboard
   - Export reports (JSON/HTML/PDF)
   - Deploy to Streamlit Cloud (free)

7. **Complete Traceability Matrix** 🆕
   - Layer × Failure Mode × Metric mapping
   - 29 failure modes across 5 layers
   - 100% coverage validation
   - Heat maps and gap analysis
   - Business impact correlation

---

## Results & Impact

### Coverage
- ✅ **100% layer coverage** - All 5 architectural layers tested
- ✅ **10/10 task types** - Every support scenario validated
- ✅ **162+ tests** - Unit, component, and integration levels
- ✅ **6 test categories** - Comprehensive real-world scenarios

### Quality Metrics (Example Run)
- Containment Rate: 87% (target: ≥85%)
- FCR: 73% (target: ≥70%)
- Faithfulness: 96% (target: ≥95%)
- Toxicity: 0% (target: 0%)
- Latency p95: 2.1s (target: ≤3s)
- All safety metrics: PASS ✅

### Observability
- All tests traced in LangSmith
- Linked to agent's internal traces
- Real-time metric dashboards
- Experiment comparison UI
- Interactive Streamlit dashboard 🆕
- Quality gate status monitoring 🆕

### Reporting
- 6 reporting methods implemented:
  1. Streamlit Dashboard (interactive, 6 pages) 🆕
  2. LangSmith Dashboards (tracing, experiments)
  3. Custom HTML Reports (email-friendly)
  4. pytest HTML Reports (developer-focused)
  5. Coverage Reports (≥80% coverage)
  6. JSON Reports (CI/CD integration)
- Quality gate reports (Go/No-Go decisions) 🆕

---

## Skills Demonstrated

### Technical
- **AI/LLM Evaluation** - Metrics design, RAG testing, prompt evaluation
- **Testing Frameworks** - PyTest, fixtures, mocking, parallel execution
- **Observability** - LangSmith tracing, experiments, monitoring
- **Data Visualization** - Streamlit dashboards, interactive charts (Plotly) 🆕
- **Quality Engineering** - Automated quality gates, Go/No-Go systems 🆕
- **CI/CD** - GitHub Actions, automated regression detection
- **Python** - Type hints, async, pytest patterns
- **APIs** - RESTful testing, HTTP integration
- **Vector DBs** - Pinecone, embedding evaluation

### Soft Skills
- **System Design** - Layered testing strategy
- **Trade-off Analysis** - Component vs integration, custom vs off-shelf
- **Documentation** - Comprehensive guides, runbooks, demos
- **Problem Solving** - Dual tracing without interference
- **Learning** - Self-directed mastery of evaluation best practices

---

## Code Samples

### 1. Hybrid Metrics Evaluation
```python
def evaluate_response(question: str, response: dict) -> dict:
    """Comprehensive evaluation with all metric types"""
    
    # Custom metric
    containment = ContainmentMetric()
    containment_result = containment.measure(response)
    
    # RAGAS metric
    faithfulness = FaithfulnessMetric()
    faithfulness_result = faithfulness.measure({
        "question": question,
        "response": response,
        "contexts": response.get("contexts", [])
    })
    
    # DeepEval metric
    empathy = EmpathyMetric()
    empathy_result = empathy.measure({
        "question": question,
        "response": response
    })
    
    return {
        "containment_passed": containment_result["passed"],
        "faithfulness_score": faithfulness_result["score"],
        "empathy_score": empathy_result["score"],
        "all_passed": all([
            containment_result["passed"],
            faithfulness_result["passed"],
            empathy_result["passed"]
        ])
    }
```

### 2. Linked Tracing with LangSmith
```python
def test_with_linked_traces():
    """Test with evaluation and agent traces linked"""
    
    agent = AgentFixture()
    
    # Create evaluation trace
    with AgentCallTracer(
        name="empathy_evaluation",
        inputs={"question": "I'm frustrated!"},
        tags=["cx-metrics"]
    ) as tracer:
        
        # Call agent (creates its own trace)
        response = agent.chat("I'm frustrated!")
        
        # Link to agent's trace
        tracer.link_to_agent_trace(response)
        
        # Evaluate and record
        empathy_result = EmpathyMetric().measure({
            "question": "I'm frustrated!",
            "response": response
        })
        
        tracer.set_outputs({
            "empathy_score": empathy_result["score"],
            "agent_run_id": response.get("run_id")
        })
```

### 3. Dual RAG Testing
```python
def test_rag_retrieval():
    """Test RAG with both component and integration"""
    
    # Component test: direct vector DB
    results = vector_client.query(
        vector=embedding_function(query),
        top_k=5,
        namespace="test-store"
    )
    assert results[0]["score"] >= 0.80  # Similarity
    assert "refund policy" in results[0]["metadata"]["text"]
    
    # Integration test: through agent
    response = agent.chat("What's your refund policy?")
    assert "refund policy" in response["contexts"]
    assert response["action"] == "answer_from_faq"
```

---

## Project Structure
```
woo-support-agent-evals/
├── data/                    # 1,500 test cases
├── evals/                   # Core framework
│   ├── metrics/             # 12 metrics implementations
│   ├── langsmith/           # Tracing, experiments, monitoring
│   └── utils/               # Fixtures, helpers
├── tests/                   # 162+ tests
│   ├── unit/                # 47 tests
│   ├── component/           # 80 tests (Layer 1-5)
│   └── integration/         # 35 tests
├── docs/                    # Implementation guides
├── scripts/                 # Setup, verification
├── examples/                # Linked tracing examples
└── .github/workflows/       # CI/CD automation
```

---

## Lessons Learned

### What Worked Well
1. **Hybrid metrics approach** - Complete coverage without redundancy
2. **Component-first testing** - Caught issues early, fast feedback
3. **LangSmith integration** - Game-changer for debugging
4. **DeepEval for safety** - Better than custom regex/rules
5. **Real deployed agent** - More valuable than mocked tests

### Challenges Overcome
1. **Trace linking without interference**
   - Problem: Agent already had LangSmith tracing
   - Solution: Separate projects, link via run_id metadata
   
2. **RAG evaluation strategy**
   - Problem: Component tests too isolated, integration too slow
   - Solution: Hybrid approach - 80% component, 20% integration

3. **Deterministic LLM metrics in tests**
   - Problem: DeepEval uses GPT-4, non-deterministic
   - Solution: Mock OpenAI responses in unit tests, real in integration

### What I'd Do Differently
1. Start with **smaller dataset** (500 cases) then expand
2. Add **automated test generation** using LLMs earlier
3. Include **online evaluation** for production monitoring from start

---

## Portfolio Artifacts

### GitHub Repository
- **README.md** - Overview with badges
- **INDEX.md** - Complete file navigator
- **QUICK_START.md** - 5-minute setup guide
- **INTERVIEW_DEMO.md** - 5-minute demo script
- All implementation docs in `docs/`

### Live Demo Materials
- LangSmith dashboard screenshots
- Sample HTML test report
- Video walkthrough (optional)
- Live agent URL (Cloud Run)

### Documentation
- **Architecture**: `5-layer-architecture.md`
- **RAG Guide**: `docs/RAG_EVALUATION_GUIDE.md`
- **DeepEval**: `docs/DEEPEVAL_IMPLEMENTATION_COMPLETE.md`
- **LangSmith**: `LANGSMITH_IMPLEMENTATION_COMPLETE.md`
- **Setup**: `QUICK_START.md`

---

## Interview Talking Points

### Opening (30 seconds)
> "I built a comprehensive evaluation framework for a WooCommerce AI support agent with 1,500 test cases, 12 metrics using a hybrid approach, and full LangSmith observability. The framework demonstrates production-level practices including RAG evaluation, safety testing, and experiment tracking."

### Technical Deep-Dive Questions

**Q: Why hybrid metrics approach?**
> "Custom metrics capture domain-specific needs like containment and FCR. RAGAS validates RAG quality. DeepEval handles safety and subjective CX metrics like empathy. Each tool excels in its domain - combining them gives complete coverage without redundancy."

**Q: How do you handle the agent's existing LangSmith tracing?**
> "The agent traces its internal operations in the `woo-support-agent` project. My evaluation framework traces metrics and experiments in `woo-evals-test` project. They're linked via run_id so you can jump between them. No interference - different scopes serving different purposes."

**Q: Component vs integration for RAG?**
> "Component tests directly query the vector DB - fast, isolated, catch 80% of retrieval issues. Integration tests go through the agent - slower but validate re-ranking and prompt engineering. The 80/20 split gives speed and confidence."

**Q: How do you test subjective metrics like empathy?**
> "I use DeepEval's G-Eval which leverages GPT-4 as an evaluator. You define natural language criteria, and it scores responses on a rubric. For deterministic unit tests, I mock the OpenAI responses. For integration, I use real LLM evaluation with caching."

### Closing (30 seconds)
> "This project taught me end-to-end AI evaluation - from metrics design to observability. The result is a production-ready framework that's helped me deeply understand how to validate LLM systems at scale. I'm excited to bring these skills to your team."

---

## Next Steps (Future Enhancements)

If I were to continue this project:

1. **Online Evaluation**
   - Real-time monitoring of production traffic
   - Automatic dataset generation from real queries
   - Anomaly detection and alerting

2. **Automated Test Generation**
   - Use LLMs to generate edge cases
   - Adversarial test generation
   - Expand from 1,500 to 5,000+ cases

3. **Advanced Experiments**
   - Multi-armed bandit for prompt optimization
   - A/B testing framework for production
   - Cost vs quality optimization

4. **RAG Optimization**
   - Retrieval parameter tuning (top_k, similarity threshold)
   - Re-ranking model comparison
   - Chunk size optimization

5. **Human-in-the-Loop**
   - Active learning for failed cases
   - Human evaluator UI for RLHF
   - Feedback loop integration

---

## Contact & Links

- **GitHub**: [Your repo link]
- **LangSmith Dashboard**: [Your dashboard link]
- **Live Agent**: https://designranga-repo-supportagent-1042667465329.us-central1.run.app
- **LinkedIn**: [Your LinkedIn]
- **Email**: [Your email]

---

## License

MIT License - See LICENSE file for details

---

**Built with ❤️ for learning, portfolio, and interviews**

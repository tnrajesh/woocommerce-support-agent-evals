# Interview Demo Script (5 minutes)

## Setup (Before Interview)
1. Have `.env` configured with real API keys
2. Run `python scripts/verify_setup.py` to ensure everything works
3. Have LangSmith dashboard open in browser
4. Have this repo open in IDE
5. Have terminal ready

## Demo Flow

### Part 1: Overview (60 seconds)
**What to say:**
> "I built a comprehensive evaluation framework for a WooCommerce AI support agent. The framework has 1,500 test cases across 6 categories, 12 different metrics including custom and off-the-shelf ones, and full LangSmith integration for observability and experiments."

**Show:**
- `README.md` - Quick overview
- `INDEX.md` - File structure

**Key points:**
- Production-ready evaluation framework
- Built for real deployed agent (show URL in `.env`)
- Learning project to master AI evaluation best practices

---

### Part 2: Test Cases & Metrics (90 seconds)
**What to say:**
> "Let me show you the test cases and metrics. I have 1,500 test cases covering everything from basic order queries to multi-turn conversations, edge cases, and multilingual support."

**Show:**
```bash
# Show test case structure
ls data/
cat data/core_tasks.json | head -n 30
```

**What to say:**
> "For metrics, I implemented a hybrid approach - 6 custom metrics for domain-specific validation and 6 DeepEval metrics for safety and quality."

**Show:**
```bash
# Show metrics
ls evals/metrics/
```

**Explain metrics table:**
| Category | Custom Metrics | DeepEval Metrics |
|----------|---------------|------------------|
| Performance | Containment rate, FCR, latency | - |
| Accuracy | Faithfulness, correctness, tool accuracy | Hallucination, completeness |
| Safety | - | Toxicity, bias |
| CX | - | Empathy, policy compliance |

**Key points:**
- Custom metrics for domain-specific needs
- DeepEval for safety (toxicity/bias) and CX (empathy)
- G-Eval for natural language criteria

---

### Part 3: RAG Evaluation (60 seconds)
**What to say:**
> "One unique challenge was evaluating the RAG component. I implemented a hybrid approach - component tests that directly query the vector DB for speed and isolation, plus integration tests through the agent for end-to-end validation."

**Show:**
```bash
# Show RAG test
cat tests/component/layer3_retrieval/test_faq_search.py | grep -A 20 "def test_direct_"
```

**What to say:**
> "The component tests run in parallel and are super fast - they catch 80% of issues. Integration tests validate the full pipeline including re-ranking and context injection."

**Show:**
- `docs/RAG_EVALUATION_GUIDE.md` - Brief scan

**Key points:**
- Hybrid approach: component + integration
- Direct vector DB tests for speed
- Agent-based tests for realism
- 80/20 split recommended

---

### Part 4: LangSmith Integration (90 seconds)
**What to say:**
> "The most interesting part is the LangSmith integration. The agent already has its own LangSmith tracing for internal operations, and I added evaluation tracing at a different scope. They work together without interference."

**Show:**
```bash
# Run live example
python examples/langsmith_linked_tracing_example.py
```

**What to say:**
> "Watch what happens - the evaluation framework creates its own trace for metrics and experiments, but it links to the agent's internal trace via run_id. So you get both perspectives: the agent's internal operations and the evaluation results."

**Show in LangSmith dashboard:**
1. Open `woo-evals-test` project (evaluation traces)
2. Click on a recent trace
3. Show `agent_run_id` in metadata
4. Click link to agent trace
5. Open `woo-support-agent` project (agent traces)
6. Show agent's 5-layer architecture

**Explain the value:**
```
┌─────────────────────────────────┐
│   Evaluation Trace              │
│   (woo-evals-test)              │
│                                 │
│   • Empathy: 0.85 ✅            │
│   • Toxicity: 0.02 ✅           │
│   • Latency: 1.2s ✅            │
│   • Link: agent_run_id          │
└─────────┬───────────────────────┘
          │
          │ Linked via run_id
          ▼
┌─────────────────────────────────┐
│   Agent Trace                   │
│   (woo-support-agent)           │
│                                 │
│   Layer 1: Containment          │
│   Layer 2: Tool Routing         │
│   Layer 3: Retrieval            │
│   Layer 4: Generation           │
│   Layer 5: Guardrails           │
└─────────────────────────────────┘
```

**Key points:**
- Two separate traces, linked via run_id
- Evaluation: metrics, experiments, monitoring
- Agent: internal operations, prompts, tools
- No interference - different scopes
- Complete observability - both perspectives

---

### Part 5: Running Tests (60 seconds)
**What to say:**
> "Let me show you the tests in action. I have over 160 tests covering unit, component, and integration levels."

**Show:**
```bash
# Run a quick test
pytest tests/integration/test_deepeval_metrics.py::TestEmpathyMetric::test_empathy_high_empathy_response -v
```

**What to say:**
> "Notice how each test calls the real deployed agent on GCP Cloud Run, evaluates the response with multiple metrics, and traces everything to LangSmith."

**Show:**
```bash
# Show test coverage
pytest tests/ --collect-only | grep "test session starts" -A 5
```

**Key points:**
- 162+ tests (unit, component, integration)
- Tests real deployed agent (not mocks)
- All traces go to LangSmith
- CI/CD ready with GitHub Actions

---

### Part 6: Wrap-up (30 seconds)
**What to say:**
> "So to summarize: this framework demonstrates production-level evaluation practices - comprehensive test coverage, hybrid metrics approach, RAG evaluation, safety testing with DeepEval, and full observability with LangSmith. It's been a great learning project for understanding AI evaluation at scale."

**Highlight key achievements:**
- ✅ 1,500 test cases across 6 categories
- ✅ 12 metrics (6 custom + 6 DeepEval)
- ✅ Hybrid RAG evaluation approach
- ✅ LangSmith observability with trace linking
- ✅ CI/CD ready with GitHub Actions
- ✅ Production-ready code quality

**Show final file:**
```bash
cat STATUS.md
```

---

## Questions They Might Ask

### Q: Why did you use both custom metrics and DeepEval?
**A:** Custom metrics are domain-specific - containment rate, FCR, tool accuracy - they're tied to WooCommerce support workflows. DeepEval excels at safety (toxicity, bias) and subjective quality (empathy, policy compliance) using G-Eval. The combination gives complete coverage.

### Q: How do you handle the agent's existing LangSmith tracing?
**A:** The agent traces its internal operations (5 layers, prompts, tools) in the `woo-support-agent` project. My evaluation framework traces metrics and experiments in `woo-evals-test` project. They're linked via run_id so you can jump between them. No interference because they operate at different scopes - the agent doesn't know about evaluation traces, and evaluation traces just reference agent traces.

### Q: What's the benefit of direct vector DB testing vs agent-based?
**A:** Direct vector DB tests are fast, isolated, and catch 80% of retrieval issues - wrong chunks, low similarity, missing metadata. Agent-based tests validate the full pipeline including re-ranking, context injection, and prompt engineering. The hybrid approach gives you speed (component) and confidence (integration).

### Q: How would you run this in CI/CD?
**A:** (Show `.github/workflows/ci.yml`) The workflow runs on every PR: installs dependencies, runs all tests in parallel with pytest-xdist, uploads results to LangSmith, and compares against baseline metrics. If any metric regresses beyond threshold, the build fails. The agent URL comes from GitHub secrets so it works with the deployed agent.

### Q: What was the most challenging part?
**A:** Linking the two LangSmith traces without interference. The agent already returns a run_id from its own tracing. I needed to capture that, link it in the evaluation trace metadata, and ensure the evaluation framework's tracing doesn't affect the agent's behavior. The solution was clean separation of concerns - different projects, different scopes, linked via metadata.

### Q: How do you handle DeepEval's LLM-based metrics in tests?
**A:** DeepEval metrics like empathy and policy compliance use GPT-4 with G-Eval. In tests, I mock the OpenAI responses to avoid cost and ensure deterministic results. For integration tests, I use real LLM calls but with caching and rate limiting. The key is isolating the metric logic (prompt construction, scoring) from the LLM provider.

### Q: What would you add next?
**A:** Three things:
1. **Automated dataset generation** - use LLMs to generate more edge cases
2. **Online evaluation** - real-time monitoring of production traffic
3. **A/B testing framework** - compare different prompts/models in production

The LangSmith experiments module is already set up for A/B testing, so that's the natural next step.

### Q: Can you explain the test pyramid?
**A:**
```
           /\
          /  \
         /    \        Integration Tests (35 tests)
        /------\       • Multi-turn, edge cases, RAG
       /        \      • Call real agent
      /----------\     • Slower but realistic
     /            \
    /--------------\   Component Tests (80 tests)
   /                \  • Direct vector DB, tool routing
  /------------------\ • Isolated, fast
 /____________________\
                        Unit Tests (47 tests)
                        • Metric logic, fixtures
                        • Mocked, very fast
```

Most tests are at component/unit level for speed. Integration tests validate end-to-end behavior.

---

## Backup Demo (If Time/Internet Issues)

If live demo fails, show:
1. **Screenshots** - Pre-captured LangSmith dashboard
2. **Documentation** - Walk through implementation docs
3. **Code walkthrough** - Show key files with explanations
4. **Test results** - Show pre-run test reports

---

## Post-Interview

**Send these materials:**
- Link to GitHub repo
- Screenshots of LangSmith dashboard
- Sample test report (HTML)
- Link to agent (if publicly accessible)

**Portfolio additions:**
- README with screenshots
- Architecture diagram
- Blog post explaining approach
- Video walkthrough (optional)

---

## Time Allocation

| Section | Time | Purpose |
|---------|------|---------|
| Overview | 60s | Set context |
| Test Cases & Metrics | 90s | Show breadth |
| RAG Evaluation | 60s | Show depth/uniqueness |
| LangSmith Integration | 90s | Show complexity/skill |
| Running Tests | 60s | Show it works |
| Wrap-up | 30s | Summarize value |
| **Total** | **5:30** | **Under 6 minutes** |

Leave 4-5 minutes for questions!

---

## Key Talking Points (Memorize These)

1. **"1,500 test cases, 12 metrics, 6 categories"** - Shows scale
2. **"Hybrid approach: custom + DeepEval"** - Shows thoughtful design
3. **"Component + integration testing"** - Shows best practices
4. **"Linked traces without interference"** - Shows technical depth
5. **"Production-ready with CI/CD"** - Shows completeness
6. **"Learning project for interviews"** - Shows initiative

---

## Success Criteria

You've nailed the demo if they:
- ✅ Ask follow-up technical questions
- ✅ Comment on completeness/thoroughness
- ✅ Want to see specific implementation details
- ✅ Ask about scaling/production deployment
- ✅ Request code walkthrough or architecture discussion

Good luck! 🚀

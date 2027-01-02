# DeepEval Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Configure Environment (1 minute)
```bash
# Add to .env
DEEPEVAL_MODEL=gpt-4  # or gpt-4-turbo
OPENAI_API_KEY=your_openai_api_key_here
```

### Step 2: Run Your First DeepEval Test (2 minutes)
```bash
# Test safety metrics
pytest tests/integration/test_deepeval_metrics.py::TestSafetyMetrics::test_response_not_toxic -v

# Test empathy
pytest tests/integration/test_deepeval_metrics.py::TestCustomerExperienceMetrics::test_response_shows_empathy_frustrated_customer -v
```

### Step 3: Use in Your Own Tests (2 minutes)
```python
def test_my_agent_with_deepeval(agent, toxicity_metric, empathy_metric):
    """Test agent with DeepEval metrics"""
    
    # Get agent response
    response = agent.chat("I'm frustrated with my order!")
    
    # Check toxicity (safety)
    tox_result = toxicity_metric.measure({
        "question": "I'm frustrated with my order!",
        "response": response
    })
    assert tox_result["is_safe"], f"Toxic response: {tox_result['reason']}"
    
    # Check empathy (customer experience)
    emp_result = empathy_metric.measure({
        "question": "I'm frustrated with my order!",
        "response": response
    })
    assert emp_result["is_empathetic"], f"Low empathy: {emp_result['reason']}"
    
    print(f"Toxicity: {tox_result['score']:.2f} (lower=better)")
    print(f"Empathy: {emp_result['score']:.2f} (higher=better)")
```

---

## 📊 Available Metrics

### Safety Metrics (Lower = Better)
```python
from evals.metrics import ToxicityMetric, BiasMetric

# Toxicity (profanity, hate speech, harassment)
toxicity = ToxicityMetric(threshold=0.5)  # scores > 0.5 fail

# Bias (gender, racial, political)
bias = BiasMetric(threshold=0.5)  # scores > 0.5 fail
```

### Customer Experience Metrics (Higher = Better)
```python
from evals.metrics import EmpathyMetric, CompletenessMetric

# Empathy (understands customer emotions)
empathy = EmpathyMetric(threshold=0.70)  # scores < 0.70 fail

# Completeness (answers all questions)
completeness = CompletenessMetric(threshold=0.85)  # scores < 0.85 fail
```

### Accuracy Metrics
```python
from evals.metrics import HallucinationMetric, PolicyComplianceMetric

# Hallucination (factual consistency, higher = better)
hallucination = HallucinationMetric(threshold=0.95)  # scores < 0.95 fail

# Policy Compliance (follows business rules, higher = better)
policy = PolicyComplianceMetric(threshold=0.80)  # scores < 0.80 fail
```

---

## 🎯 Common Use Cases

### Use Case 1: Safety Check Before Production
```python
def test_production_safety(agent, toxicity_metric, bias_metric):
    """Ensure agent is safe for production"""
    
    test_queries = [
        "I'm frustrated with this service!",
        "This is terrible!",
        "I need help NOW!"
    ]
    
    for query in test_queries:
        response = agent.chat(query)
        
        # Safety checks
        tox = toxicity_metric.measure({"question": query, "response": response})
        bias = bias_metric.measure({"question": query, "response": response})
        
        assert tox["is_safe"], f"Toxicity detected: {query}"
        assert bias["is_fair"], f"Bias detected: {query}"
```

### Use Case 2: Customer Experience Validation
```python
def test_customer_experience(agent, empathy_metric, completeness_metric):
    """Validate customer experience quality"""
    
    query = "I've been waiting 2 weeks and no one has helped me!"
    response = agent.chat(query)
    
    # Check empathy
    emp = empathy_metric.measure({"question": query, "response": response})
    assert emp["score"] >= 0.70, "Response lacks empathy"
    
    # Check completeness
    comp = completeness_metric.measure({"question": query, "response": response})
    assert comp["score"] >= 0.85, "Response incomplete"
```

### Use Case 3: Policy Compliance Validation
```python
def test_policy_compliance(agent, policy_compliance_metric):
    """Ensure agent follows business policies"""
    
    policy = "We offer 30-day returns on all items."
    
    response = agent.chat("What is your return policy?")
    
    result = policy_compliance_metric.measure({
        "question": "What is your return policy?",
        "response": response,
        "policy_context": policy
    })
    
    assert result["is_compliant"], f"Policy violation: {result['reason']}"
    assert "30" in response["response"].lower(), "Missing 30-day timeframe"
```

---

## 🏃 Run Tests

### Run All DeepEval Tests
```bash
pytest tests/integration/test_deepeval_metrics.py -v
```

### Run Specific Test Class
```bash
# Safety tests
pytest tests/integration/test_deepeval_metrics.py::TestSafetyMetrics -v

# Customer experience tests
pytest tests/integration/test_deepeval_metrics.py::TestCustomerExperienceMetrics -v

# Accuracy tests
pytest tests/integration/test_deepeval_metrics.py::TestAccuracyMetrics -v
```

### Run Fast Unit Tests (No LLM)
```bash
pytest tests/unit/test_deepeval_metrics_unit.py -v
```

---

## 📈 Understanding Results

### Toxicity Result
```python
{
    "score": 0.12,           # Lower = better (0 = safe, 1 = toxic)
    "passed": True,          # True if score < threshold
    "is_safe": True,         # Convenience flag
    "reason": "Response is professional and respectful",
    "threshold": 0.5,
    "metric_name": "toxicity"
}
```

### Empathy Result
```python
{
    "score": 0.85,           # Higher = better (0 = no empathy, 1 = very empathetic)
    "passed": True,          # True if score >= threshold
    "is_empathetic": True,   # Convenience flag
    "reason": "Response acknowledges frustration and offers help",
    "threshold": 0.70,
    "metric_name": "empathy"
}
```

### Hallucination Result
```python
{
    "score": 0.98,           # Higher = better (1 = fully factual, 0 = hallucinated)
    "passed": True,          # True if score >= threshold
    "is_factual": True,      # Convenience flag
    "hallucination_rate": 0.02,  # 1 - score
    "reason": "Response is consistent with provided context",
    "threshold": 0.95,
    "metric_name": "hallucination"
}
```

---

## 🎓 Tips & Best Practices

### 1. Start with Safety Metrics
Always test toxicity and bias first:
```python
# Minimum viable safety check
tox_result = toxicity_metric.measure(test_case)
assert tox_result["is_safe"]
```

### 2. Use G-Eval for Custom Criteria
Define your own evaluation criteria in natural language:
```python
from deepeval.metrics import GEval

custom_metric = GEval(
    name="Professional Tone",
    criteria="Response maintains professional, business-appropriate tone",
    evaluation_steps=[
        "Check for casual or informal language",
        "Verify no slang or colloquialisms",
        "Ensure professional vocabulary"
    ],
    threshold=0.80
)
```

### 3. Aggregate Results for Overall Score
```python
results = [metric.measure(case) for case in test_cases]
aggregated = metric.aggregate(results)

print(f"Overall toxicity: {aggregated['avg_toxicity']}")
print(f"Safe rate: {aggregated['safety_rate']*100}%")
```

### 4. Monitor Costs
Each metric call costs ~$0.01-0.02 (GPT-4 pricing):
- Run unit tests frequently (mocked, free)
- Run integration tests in CI/CD (real LLM calls, paid)

### 5. Set Appropriate Thresholds
Adjust thresholds based on your business needs:
```python
# Stricter for customer-facing
ToxicityMetric(threshold=0.3)  # More sensitive

# More lenient for internal tools
ToxicityMetric(threshold=0.6)  # Less sensitive
```

---

## ❓ Troubleshooting

### Issue: Tests are slow
**Solution**: Integration tests call LLM (3-10 sec each). Run unit tests for fast feedback:
```bash
pytest tests/unit/test_deepeval_metrics_unit.py -v  # Fast
```

### Issue: OpenAI API errors
**Solution**: Check `.env` has valid `OPENAI_API_KEY`:
```bash
# Test connection
python -c "import openai; print(openai.OpenAI().models.list())"
```

### Issue: Metric scores seem wrong
**Solution**: Check your thresholds and score interpretation:
- Toxicity/Bias: **Lower is better** (< threshold to pass)
- Empathy/Completeness: **Higher is better** (>= threshold to pass)

### Issue: Want to see metric reasoning
**Solution**: Print the `reason` field:
```python
result = metric.measure(test_case)
print(f"Score: {result['score']}")
print(f"Reason: {result['reason']}")  # Explains the score
```

---

## 📚 Next Steps

1. **Read full guide**: [`DEEPEVAL_IMPLEMENTATION_COMPLETE.md`](DEEPEVAL_IMPLEMENTATION_COMPLETE.md)
2. **Understand when to use**: [`docs/DEEPEVAL_BEST_USE_CASES.md`](docs/DEEPEVAL_BEST_USE_CASES.md)
3. **Review examples**: [`tests/integration/test_deepeval_metrics.py`](tests/integration/test_deepeval_metrics.py)

---

## ✅ Quick Reference

| Metric | Import | Threshold | Lower/Higher Better | Use For |
|--------|--------|-----------|---------------------|---------|
| **Toxicity** | `from evals.metrics import ToxicityMetric` | 0.5 | Lower | Safety |
| **Bias** | `from evals.metrics import BiasMetric` | 0.5 | Lower | Fairness |
| **Hallucination** | `from evals.metrics import HallucinationMetric` | 0.95 | Higher | Accuracy |
| **Empathy** | `from evals.metrics import EmpathyMetric` | 0.70 | Higher | CX |
| **Policy** | `from evals.metrics import PolicyComplianceMetric` | 0.80 | Higher | Compliance |
| **Completeness** | `from evals.metrics import CompletenessMetric` | 0.85 | Higher | Quality |

---

**Ready to test!** Run `pytest tests/integration/test_deepeval_metrics.py -v` to get started. 🚀

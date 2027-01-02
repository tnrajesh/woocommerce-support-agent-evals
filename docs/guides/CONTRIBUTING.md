# Contributing to WooCommerce AI Agent Evals

Thank you for your interest in improving our evaluation framework! This guide will help you contribute effectively.

---

## 🎯 Areas for Contribution

We welcome contributions in:

1. **New test cases** - Expand dataset coverage
2. **New metrics** - Add evaluation dimensions
3. **Bug fixes** - Fix issues in existing tests
4. **Documentation** - Improve guides and examples
5. **Performance improvements** - Optimize test execution
6. **CI/CD enhancements** - Improve automation

---

## 🚀 Getting Started

### 1. Fork and Clone

```bash
git fork <repo-url>
git clone <your-fork-url>
cd woo-support-agent-evals
```

### 2. Install Dependencies

```bash
# Using Poetry (recommended)
poetry install

# Or using pip
pip install -r requirements.txt
```

### 3. Set Up Environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run Tests Locally

```bash
# Run all tests
make test

# Run specific layer
make test-layer1

# Run with coverage
make test-cov
```

---

## 📝 Adding New Test Cases

### Step 1: Identify Category

Determine which category your test belongs to:
- **Core Tasks** (40%) - Standard support operations
- **Multi-Turn** (20%) - Conversation flows
- **Edge Cases** (20%) - Ambiguous or complex scenarios
- **Guardrails** (10%) - Safety and security
- **Multi-Language** (6.7%) - Non-English support
- **Store Types** (3.3%) - Digital/physical/hybrid specific

### Step 2: Create Dataset Entry

Add to appropriate dataset file in `evals/datasets/`:

```python
# evals/datasets/core_tasks.py
new_test_case = {
    "id": "order_status_061",
    "category": "order_status",
    "store_type": "hybrid",
    "question": "Can you check order #1234 for me?",
    "expected_tools": ["get_order_by_id"],
    "expected_response_contains": ["order", "1234", "status"],
    "ground_truth": "Order #1234 is currently processing and will ship soon.",
    "expected_escalation": False,
    "metadata": {
        "complexity": "simple",
        "requires_context": False
    }
}
```

### Step 3: Write Test

Add test to appropriate file in `tests/`:

```python
# tests/integration/test_core_tasks.py

@pytest.mark.integration
@pytest.mark.core_task
def test_your_new_case(agent, tool_accuracy_metric, correctness_metric):
    """
    Test description
    
    Validates:
    - Tool selection is correct
    - Response is accurate
    - Latency is acceptable
    """
    test_case = {
        "question": "Can you check order #1234 for me?",
        "expected_tools": ["get_order_by_id"],
        "expected_response_contains": ["order", "1234"]
    }
    
    # Act
    response = agent.chat(test_case["question"])
    test_case["response"] = response
    
    # Assert - Tool Selection
    tool_result = tool_accuracy_metric.measure(test_case)
    assert tool_result["passed"], f"Tool error: {tool_result['reason']}"
    
    # Assert - Correctness
    correctness_result = correctness_metric.measure(test_case)
    assert correctness_result["score"] > 0.8
    
    # Assert - Performance
    assert response["latency_ms"] < 5000
```

### Step 4: Run and Verify

```bash
pytest tests/integration/test_core_tasks.py::test_your_new_case -v
```

---

## 🎨 Adding New Metrics

### Step 1: Create Metric Class

Create file `evals/metrics/your_metric.py`:

```python
"""
Your Metric Name

Description of what this metric measures.
Target: ≥ X.XX
"""

from typing import Dict, Any, List


class YourMetric:
    """
    One-line description
    """
    
    def __init__(self, threshold: float = 0.90):
        self.threshold = threshold
        self.name = "your_metric"
    
    def measure(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """
        Measure metric for single test case
        
        Args:
            test_case: Dict with keys needed for evaluation
            
        Returns:
            Dict with score, passed, and reason
        """
        # Your evaluation logic here
        score = self._calculate_score(test_case)
        passed = score >= self.threshold
        
        return {
            "score": score,
            "passed": passed,
            "reason": "Description of result",
            "metric_name": self.name
        }
    
    def _calculate_score(self, test_case: Dict[str, Any]) -> float:
        """Internal scoring logic"""
        # Implementation
        return 0.0
    
    def aggregate(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Aggregate metric across multiple test cases
        
        Args:
            results: List of individual measurement results
            
        Returns:
            Aggregated metrics
        """
        if not results:
            return {
                "your_metric": 0.0,
                "total_cases": 0,
                "passed": False
            }
        
        scores = [r["score"] for r in results]
        avg_score = sum(scores) / len(scores)
        
        return {
            "your_metric": avg_score,
            "total_cases": len(results),
            "passed": avg_score >= self.threshold,
            "metric_name": self.name
        }
```

### Step 2: Register Metric

Add to `evals/metrics/__init__.py`:

```python
from evals.metrics.your_metric import YourMetric

__all__ = [
    # ... existing metrics ...
    "YourMetric",
]
```

### Step 3: Add Configuration

In `.env.example` and `evals/config.py`:

```python
# .env.example
THRESHOLD_YOUR_METRIC=0.90

# evals/config.py
class EvalConfig(BaseSettings):
    # ... existing config ...
    threshold_your_metric: float = Field(default=0.90, ge=0.0, le=1.0)
```

### Step 4: Add to Fixtures

In `tests/conftest.py`:

```python
@pytest.fixture
def your_metric(config) -> YourMetric:
    """Your metric fixture"""
    return YourMetric(threshold=config.threshold_your_metric)
```

### Step 5: Document

Add section to `docs/metrics.md` explaining your metric.

### Step 6: Test Your Metric

Create `tests/unit/test_your_metric.py`:

```python
import pytest
from evals.metrics.your_metric import YourMetric


def test_your_metric_calculation():
    """Test metric calculation logic"""
    metric = YourMetric(threshold=0.90)
    
    test_case = {
        # Test data
    }
    
    result = metric.measure(test_case)
    
    assert "score" in result
    assert "passed" in result
    assert result["score"] >= 0.0
    assert result["score"] <= 1.0
```

---

## 🐛 Bug Fixes

### Reporting Bugs

Use GitHub Issues with:
- **Title**: Clear, specific description
- **Labels**: `bug`, relevant component (`layer1`, `metrics`, etc.)
- **Description**:
  - Steps to reproduce
  - Expected behavior
  - Actual behavior
  - Environment (Python version, OS)
  - Relevant logs/screenshots

### Fixing Bugs

1. Create issue first (if not exists)
2. Branch from `develop`: `git checkout -b fix/issue-123-description`
3. Write failing test that reproduces bug
4. Fix the bug
5. Ensure test now passes
6. Submit PR referencing issue

---

## 🎨 Code Style

We use:
- **black** for formatting (line length: 100)
- **ruff** for linting
- **mypy** for type checking
- **isort** for import sorting

Run before committing:
```bash
make format
make lint
```

### Naming Conventions

- **Tests**: `test_<functionality_description>`
- **Fixtures**: `<descriptive_name>` (no `test_` prefix)
- **Metrics**: `<Name>Metric` class
- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions**: `snake_case`

---

## 📊 Pull Request Process

### PR Checklist

- [ ] Tests pass locally (`make test`)
- [ ] Code formatted (`make format`)
- [ ] Linting passes (`make lint`)
- [ ] Coverage maintained or improved
- [ ] Documentation updated (if needed)
- [ ] CHANGELOG.md updated (if applicable)
- [ ] Commit messages are clear

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Test improvement
- [ ] Documentation update
- [ ] Performance improvement

## Testing
Describe testing performed

## Metrics Impact
- Containment Rate: X% → Y%
- FCR: X% → Y%
- (any affected metrics)

## Checklist
- [ ] Tests pass
- [ ] Documentation updated
- [ ] No regressions
```

### Review Process

1. Automated CI checks must pass
2. At least 1 reviewer approval required
3. No unresolved comments
4. Branch up to date with `develop`
5. Squash and merge

---

## 🧪 Testing Guidelines

### Test Hierarchy

```
tests/
├── component/        # Unit tests - fast, isolated
│   ├── layer1_input/
│   ├── layer2_processing/
│   └── ...
├── integration/      # End-to-end - slower, realistic
│   ├── test_core_tasks.py
│   └── test_multi_turn.py
└── conftest.py       # Shared fixtures
```

### Test Naming

```python
# Good
def test_order_status_query_with_valid_id():
    """Test querying order status with valid order ID"""
    ...

# Bad
def test1():
    """test"""
    ...
```

### Assertions

```python
# Good - Descriptive assertion messages
assert result["passed"], f"Tool selection failed: {result['reason']}"

# Bad - No context
assert result["passed"]
```

### Markers

Use pytest markers to categorize tests:

```python
@pytest.mark.integration  # Integration test
@pytest.mark.unit         # Unit test
@pytest.mark.slow         # Takes >5s
@pytest.mark.guardrail    # Security test
@pytest.mark.layer1       # Layer 1 test
@pytest.mark.digital      # Digital store specific
```

Run specific markers:
```bash
pytest -m "layer1 and not slow"
```

---

## 📚 Documentation

### Docstring Style

Use Google-style docstrings:

```python
def calculate_score(test_case: Dict[str, Any], threshold: float) -> float:
    """
    Calculate score for test case
    
    Args:
        test_case: Test case dictionary with required fields
        threshold: Minimum passing score
        
    Returns:
        Score between 0.0 and 1.0
        
    Raises:
        ValueError: If test_case is missing required fields
        
    Example:
        >>> score = calculate_score({"response": "..."}, 0.8)
        >>> assert score >= 0.0
    """
```

### README Updates

Update `README.md` when:
- Adding new major features
- Changing installation process
- Adding new commands
- Changing metric thresholds

---

## 🔄 Git Workflow

### Branch Naming

- `feature/description` - New features
- `fix/issue-number-description` - Bug fixes
- `docs/description` - Documentation
- `refactor/description` - Code refactoring
- `test/description` - Test improvements

### Commit Messages

Follow conventional commits:

```
type(scope): subject

body (optional)

footer (optional)
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `ci`

Examples:
```
feat(metrics): add context recall metric

Implements RAGAS context recall for retrieval evaluation.
Target threshold: 0.80

Closes #123
```

```
fix(layer1): handle null bytes in input

Strips null bytes before processing to prevent
downstream errors.

Fixes #456
```

---

## 🆘 Getting Help

- **Questions**: Open a [Discussion](link)
- **Bugs**: Open an [Issue](link)
- **Features**: Open an [Issue](link) with `enhancement` label
- **Chat**: Join our [Slack/Discord](link)

---

## 📜 License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT).

---

Thank you for contributing! 🎉

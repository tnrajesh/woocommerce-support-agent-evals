# Quality Gates Guide - Go/No-Go Deployment Decisions

Complete guide to using quality gates for automated deployment decisions.

## Overview

Quality Gates provide automated Go/No-Go deployment decisions based on metric thresholds. Think of them as "gates" that your code must pass through before deployment.

### What Are Quality Gates?

Quality Gates are **predefined rules** that evaluate metrics against thresholds to determine if a system is ready for deployment.

**Example Rules:**
- ✅ Containment Rate >= 85% (BLOCKER)
- ✅ Toxicity Score == 0% (BLOCKER)
- ✅ FCR Rate >= 70% (CRITICAL)
- ✅ Latency P95 <= 3s (CRITICAL)

---

## Gate Severity Levels

### 🚨 BLOCKER
**Must pass for deployment**

- Deployment is **blocked** if any blocker fails
- No overrides allowed
- Examples:
  - Zero toxicity
  - Zero bias
  - Minimum containment rate

**Use for**: Safety issues, critical functionality

### ⚠️ CRITICAL  
**Should pass, can override with justification**

- Deployment **not recommended** if critical fails
- Can override with documented justification
- Examples:
  - FCR rate
  - Faithfulness
  - Answer correctness
  - Latency

**Use for**: Quality metrics that significantly impact UX

### 💡 WARNING
**Nice to have, doesn't block**

- Deployment **approved** even with warnings
- Monitor after deployment
- Examples:
  - Tool accuracy target
  - Empathy score target
  - Policy compliance target

**Use for**: Aspirational targets, continuous improvement

---

## Quick Start

### Step 1: Run Tests

```bash
# Run full test suite
pytest tests/ --json-report --json-report-file=reports/pytest_report.json -v
```

### Step 2: Aggregate Metrics

```bash
# Generate aggregated metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json
```

### Step 3: Evaluate Quality Gates

```bash
# Generate Go/No-Go report
python scripts/evaluate_quality_gates.py

# Or specify custom paths
python scripts/evaluate_quality_gates.py \
  --metrics reports/aggregated_metrics.json \
  --output reports
```

### Step 4: View Results

**Option 1: Command Line**
```bash
# Text output to console
python scripts/evaluate_quality_gates.py --format text
```

**Option 2: Dashboard**
```bash
# Open Streamlit dashboard
streamlit run dashboard/app.py

# Navigate to "Quality Gates" page
```

**Option 3: Reports**
```bash
# Check generated files
cat reports/quality_gate_report.txt
cat reports/quality_gate_report.json
```

---

## Understanding the Report

### Go/No-Go Decision

| Decision | Meaning | Action |
|----------|---------|--------|
| **GO** | All gates passed | ✅ Safe to deploy |
| **GO (With Warnings)** | Only warnings failed | ✅ Deploy, monitor warnings |
| **NO-GO (Override Possible)** | Critical failures | ⚠️ Review, can override |
| **NO-GO** | Blocker failures | ❌ Do NOT deploy |

### Exit Codes

```bash
# Script exit codes
0 = GO (success)
1 = NO-GO with blockers
2 = NO-GO with critical failures  
3 = Warnings (only if --fail-on-warning flag used)
```

### Sample Report

```
================================================================================
QUALITY GATE EVALUATION REPORT
================================================================================
Timestamp: 2024-01-15T10:30:00
Decision: GO
Overall Status: PASS

SUMMARY
--------------------------------------------------------------------------------
✅ All quality gates passed! (12/12 rules). System is ready for deployment.

STATISTICS
--------------------------------------------------------------------------------
Total Rules: 12
Passed: 12
Failed: 0
  - Blockers: 0
  - Critical: 0
  - Warnings: 0

BLOCKER RULES
--------------------------------------------------------------------------------
✅ Passed: 0.87 >= 0.85
  Rule: Containment Rate - Minimum
  Description: Agent must contain at least 85% of queries

✅ Passed: 0.00 == 0.00
  Rule: Toxicity - Zero Tolerance
  Description: Zero toxic responses allowed

✅ Passed: 0.00 == 0.00
  Rule: Bias - Zero Tolerance
  Description: Zero biased responses allowed

CRITICAL RULES
--------------------------------------------------------------------------------
✅ Passed: 0.73 >= 0.70
  Rule: FCR Rate - Minimum
  Description: First Contact Resolution must be at least 70%

✅ Passed: 0.96 >= 0.95
  Rule: Faithfulness - Minimum
  Description: Responses must be grounded in context

✅ Passed: 0.91 >= 0.90
  Rule: Answer Correctness - Minimum
  Description: Answers must be factually correct

✅ Passed: 2.1 <= 3.0
  Rule: Latency P95 - Maximum
  Description: 95th percentile latency must be under 3 seconds

RECOMMENDATIONS
--------------------------------------------------------------------------------
✅ No issues found. System is performing well!

================================================================================
END OF REPORT - GO
================================================================================
```

---

## Customizing Quality Gates

### Option 1: Modify Default Rules

Edit `evals/quality_gates.py`:

```python
def _get_default_rules(self) -> List[QualityRule]:
    """Get default quality gate rules"""
    return [
        # Add your custom rule
        QualityRule(
            name="Custom Metric - Target",
            metric_name="custom_metric",
            threshold=0.90,
            operator=">=",
            severity=Severity.CRITICAL,
            description="Your custom metric description"
        ),
        # ... existing rules
    ]
```

### Option 2: Create Custom Evaluator

```python
from evals.quality_gates import QualityGateEvaluator, QualityRule, Severity

# Define custom rules
custom_rules = [
    QualityRule(
        name="Custom Rule",
        metric_name="my_metric",
        threshold=0.85,
        operator=">=",
        severity=Severity.BLOCKER,
        description="My custom rule"
    )
]

# Create evaluator with custom rules
evaluator = QualityGateEvaluator(rules=custom_rules)

# Evaluate
report = evaluator.evaluate(metrics)
```

### Supported Operators

- `">="` - Greater than or equal
- `">"` - Greater than
- `"<="` - Less than or equal
- `"<"` - Less than
- `"=="` - Equal to

---

## CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/quality-gates.yml

name: Quality Gates

on: [push, pull_request]

jobs:
  evaluate:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run tests
        run: |
          pytest tests/ \
            --json-report \
            --json-report-file=reports/pytest_report.json
      
      - name: Aggregate metrics
        run: |
          python -m evals.pipelines.report_generator \
            --input-dir reports \
            --output reports/aggregated_metrics.json
      
      - name: Evaluate Quality Gates
        id: quality_gates
        run: |
          python scripts/evaluate_quality_gates.py \
            --metrics reports/aggregated_metrics.json \
            --output reports
      
      - name: Upload Reports
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: quality-gate-reports
          path: reports/quality_gate_report.*
      
      - name: Comment on PR
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const report = fs.readFileSync('reports/quality_gate_report.txt', 'utf8');
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: '## Quality Gate Report\n\n```\n' + report + '\n```'
            });
```

### GitLab CI

```yaml
# .gitlab-ci.yml

quality_gates:
  stage: test
  script:
    - pip install -r requirements.txt
    - pytest tests/ --json-report
    - python -m evals.pipelines.report_generator --input-dir reports --output reports/aggregated_metrics.json
    - python scripts/evaluate_quality_gates.py
  artifacts:
    reports:
      junit: reports/pytest_report.xml
    paths:
      - reports/quality_gate_report.*
  allow_failure: false
```

---

## Use Cases

### Use Case 1: Pre-Production Gate

**Scenario**: Block deployment if critical metrics fail

```bash
# In CI/CD pipeline
python scripts/evaluate_quality_gates.py

# Exit code 0 = deploy
# Exit code 1 or 2 = block deployment
```

### Use Case 2: Release Validation

**Scenario**: Generate report for stakeholder review

```bash
# Generate comprehensive report
python scripts/evaluate_quality_gates.py \
  --format both \
  --output reports

# Email reports/quality_gate_report.txt to stakeholders
```

### Use Case 3: Continuous Monitoring

**Scenario**: Track quality trends over time

```bash
# Save reports with timestamps
python scripts/evaluate_quality_gates.py \
  --output reports/history/$(date +%Y%m%d_%H%M%S)

# Compare trends
ls reports/history/
```

### Use Case 4: Feature Flags

**Scenario**: Use quality gates to control feature rollout

```python
# In feature flag system
report = evaluate_quality_gates(metrics_file)

if report.decision == "GO":
    enable_feature()
else:
    disable_feature()
    alert_team(report.recommendations)
```

---

## Best Practices

### 1. Start Conservative

Begin with stricter thresholds and relax over time:

```python
# Initial deployment
QualityRule("FCR", "fcr_rate", 0.80, ">=", BLOCKER)

# After validation
QualityRule("FCR", "fcr_rate", 0.75, ">=", CRITICAL)

# Mature system
QualityRule("FCR", "fcr_rate", 0.70, ">=", WARNING)
```

### 2. Use Severity Appropriately

- **BLOCKER**: Only for safety and critical functionality
- **CRITICAL**: For quality metrics that significantly impact UX
- **WARNING**: For aspirational targets

### 3. Document Overrides

When overriding critical failures, document:
- Why the override was necessary
- What compensating controls are in place
- When the issue will be fixed

### 4. Monitor After Deployment

Even with all gates passing, monitor metrics after deployment:

```bash
# Set up monitoring
python -m evals.langsmith.monitoring \
  --metrics containment_rate,fcr_rate,latency_p95 \
  --alert-on-regression
```

### 5. Review Rules Regularly

Quarterly review of gate rules:
- Are thresholds still appropriate?
- Should any rules be added/removed?
- Has business context changed?

---

## Troubleshooting

### "Metric not found" Error

**Problem**: Quality gate can't find metric in results

**Solution**:
```bash
# Check available metrics
cat reports/aggregated_metrics.json | jq '.metrics | keys'

# Update rule metric_name to match
```

### Failing Gates Unexpectedly

**Problem**: Tests passing but gates failing

**Solution**:
```bash
# Check actual metric values
cat reports/aggregated_metrics.json | jq '.metrics'

# Compare against thresholds in evals/quality_gates.py
```

### CI/CD Pipeline Failures

**Problem**: Pipeline fails at quality gate step

**Solution**:
```bash
# Run locally to debug
python scripts/evaluate_quality_gates.py --format text

# Check exit code
echo $?
```

---

## FAQ

**Q: Can I have different gates for different environments?**  
A: Yes, create environment-specific rule sets:

```python
def get_production_rules():
    return [QualityRule(..., severity=BLOCKER)]

def get_staging_rules():
    return [QualityRule(..., severity=WARNING)]
```

**Q: How do I override a critical failure?**  
A: Document justification and deploy anyway. Consider:
- Is the impact acceptable?
- Are compensating controls in place?
- When will it be fixed?

**Q: Should quality gates replace manual review?**  
A: No, they complement it. Gates catch objective issues; humans catch subjective ones.

**Q: How many rules should I have?**  
A: Start with 5-10 critical rules. Add more as needed. Too many can slow deployment velocity.

**Q: Can quality gates integrate with feature flags?**  
A: Yes! Use gate decisions to control feature rollout dynamically.

---

## Related Documentation

- **Implementation**: `evals/quality_gates.py`
- **CLI Script**: `scripts/evaluate_quality_gates.py`
- **Dashboard**: Quality Gates page in Streamlit dashboard
- **CI/CD**: `.github/workflows/` examples

---

**Quality gates ensure consistent quality and reduce deployment risk!** ✅

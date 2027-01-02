# Handling Drift in Production

## 📋 Table of Contents

1. [What is Drift?](#what-is-drift)
2. [Types of Drift](#types-of-drift)
3. [Detection Strategy](#detection-strategy)
4. [Monitoring Implementation](#monitoring-implementation)
5. [Response Playbook](#response-playbook)
6. [Prevention Strategies](#prevention-strategies)
7. [Tools & Automation](#tools--automation)

---

## What is Drift?

**Drift** occurs when your AI support agent's performance degrades or changes over time in production, even though the model itself hasn't changed.

### Common Symptoms

```
Initial Performance (Week 1):
  Containment Rate: 85%
  FCR Rate: 72%
  CSAT: 4.2/5

After 3 Months:
  Containment Rate: 78% ⚠️ -7%
  FCR Rate: 65% ⚠️ -7%
  CSAT: 3.8/5 ⚠️ -0.4

→ This is DRIFT!
```

### Why It Matters

- **Business Impact**: Lower containment = more escalations = higher costs
- **Customer Experience**: Degraded accuracy = frustrated customers
- **Silent Failure**: Often goes unnoticed until customers complain
- **Compounding Effect**: Small drifts accumulate over time

---

## Types of Drift

### 1. Data Drift (Most Common)

**Definition**: Input data distribution changes over time

**Examples:**
```
Month 1: 60% product queries, 20% shipping, 20% returns
Month 4: 30% product queries, 50% shipping, 20% returns
         ^^^^^^^^^^^^^^^^ Shift in query distribution
```

**Causes:**
- Seasonal changes (holiday shipping queries spike)
- New product launches (unfamiliar products)
- Policy changes (new return policy questions)
- Marketing campaigns (promo code inquiries)
- External events (supply chain issues)

**Detection:**
```python
# Monitor query distribution
current_distribution = {
    "product": 0.30,
    "shipping": 0.50,
    "returns": 0.20
}

baseline_distribution = {
    "product": 0.60,
    "shipping": 0.20,
    "returns": 0.20
}

# Alert if Jensen-Shannon divergence > 0.1
if js_divergence(current, baseline) > 0.1:
    alert("Data drift detected!")
```

### 2. Concept Drift

**Definition**: Relationship between inputs and outputs changes

**Examples:**
```
Before: "Where is my order?" → Check order status tool ✅
After:  "Where is my order?" → Generic response ❌
        (Tool stopped working correctly)
```

**Causes:**
- WooCommerce API changes
- Plugin updates breaking integrations
- Database schema changes
- Third-party service changes (payment gateway)

### 3. Model Drift

**Definition**: Model performance degrades without data changes

**Examples:**
- LLM API changes (GPT-4 behavior shifts)
- Context window limitations hit
- Token pricing changes affecting completeness
- Rate limiting impacting response quality

### 4. Feature Drift

**Definition**: Feature engineering breaks or becomes irrelevant

**Examples:**
- FAQ database becomes stale
- Product catalog out of date
- Embeddings drift from new content
- Retrieval indices not updated

---

## Detection Strategy

### Multi-Layer Monitoring

```
Layer 1: Real-time Metrics (Every hour)
  └─ Track: Response time, error rates, containment

Layer 2: Daily Quality Checks
  └─ Run: Sample evaluations (50 random queries)

Layer 3: Weekly Deep Dive
  └─ Analyze: Full metric suite, user feedback

Layer 4: Monthly Baseline Comparison
  └─ Compare: Against initial baseline with statistical tests
```

### Key Metrics to Monitor

#### 1. Performance Metrics (Track Daily)

```python
metrics = {
    "containment_rate": {
        "current": 0.78,
        "baseline": 0.85,
        "threshold": 0.82,  # Alert if below
        "status": "⚠️ WARNING"
    },
    "fcr_rate": {
        "current": 0.65,
        "baseline": 0.72,
        "threshold": 0.68,
        "status": "⚠️ WARNING"
    },
    "latency_p95": {
        "current": 2.8,
        "baseline": 2.1,
        "threshold": 3.0,
        "status": "✅ OK"
    }
}
```

#### 2. Distribution Metrics (Track Weekly)

```python
# Query type distribution
query_types = monitor_distribution([
    "product_info",
    "shipping_status", 
    "returns",
    "account_issues",
    "technical_support"
])

# Compare to baseline
if distribution_shift(query_types, baseline) > threshold:
    trigger_drift_investigation()
```

#### 3. Failure Patterns (Track Daily)

```python
# Track specific failure modes
failures = {
    "tool_calling_errors": 12,  # API errors
    "timeout_errors": 5,         # Latency issues
    "hallucinations": 8,         # Factual errors
    "containment_failures": 23   # Escalations
}

# Look for spikes
if failures["tool_calling_errors"] > baseline * 2:
    alert("Tool calling drift detected!")
```

---

## Monitoring Implementation

### 1. Real-Time Dashboard Setup

**Using Streamlit (Already in repo):**

```python
# dashboard/pages/drift_monitor.py
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.title("🎯 Production Drift Monitor")

# Time range selector
time_range = st.selectbox("Time Range", 
    ["Last 24 Hours", "Last 7 Days", "Last 30 Days"])

# Key metrics with trend
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Containment Rate",
        "78%",
        delta="-7% from baseline",
        delta_color="inverse"
    )

with col2:
    st.metric(
        "FCR Rate", 
        "65%",
        delta="-7% from baseline",
        delta_color="inverse"
    )

with col3:
    st.metric(
        "Avg Latency",
        "2.1s",
        delta="+0.3s from baseline",
        delta_color="inverse"
    )

# Drift detection chart
drift_data = load_drift_metrics(time_range)
st.line_chart(drift_data)

# Alert section
if detect_drift(drift_data):
    st.error("⚠️ Drift detected! See details below.")
    st.dataframe(get_drift_details())
```

### 2. Automated Sampling & Evaluation

**Daily Quality Checks:**

```python
# scripts/daily_drift_check.py
"""
Run daily evaluation on random production sample
"""
import random
from datetime import datetime, timedelta
from evals.quality_gates import evaluate_quality_gates

def daily_drift_check():
    # 1. Sample 50 random queries from last 24h
    queries = sample_production_queries(
        start=datetime.now() - timedelta(days=1),
        count=50
    )
    
    # 2. Re-run through agent
    results = []
    for query in queries:
        response = agent.query(query["text"])
        results.append({
            "query": query["text"],
            "response": response,
            "original_response": query["original_response"],
            "timestamp": query["timestamp"]
        })
    
    # 3. Evaluate with full metric suite
    metrics = evaluate_full_suite(results)
    
    # 4. Compare to baseline
    drift_report = compare_to_baseline(metrics, baseline_metrics)
    
    # 5. Alert if drift detected
    if drift_report["significant_drift"]:
        send_alert(drift_report)
        create_jira_ticket(drift_report)
    
    # 6. Store for trend analysis
    store_metrics(metrics, timestamp=datetime.now())
    
    return drift_report

if __name__ == "__main__":
    report = daily_drift_check()
    print(report)
```

### 3. LangSmith Integration

**Continuous Monitoring:**

```python
# evals/langsmith/drift_monitoring.py
from langsmith import Client

client = Client()

def monitor_production_metrics():
    """
    Use LangSmith to monitor production runs
    """
    # Query recent production runs
    runs = client.list_runs(
        project_name="woocommerce-support-prod",
        start_time=datetime.now() - timedelta(days=1),
        filter="metadata.environment == 'production'"
    )
    
    # Calculate metrics
    metrics = {
        "total_queries": len(runs),
        "avg_latency": sum(r.total_time for r in runs) / len(runs),
        "error_rate": sum(1 for r in runs if r.error) / len(runs),
        "containment_rate": calculate_containment(runs)
    }
    
    # Check for drift
    if metrics["containment_rate"] < baseline["containment_rate"] - 0.05:
        alert_drift("containment_rate", metrics, baseline)
    
    return metrics
```

### 4. Statistical Tests for Drift

```python
# evals/utils/drift_detection.py
from scipy import stats
import numpy as np

def detect_statistical_drift(current_metrics, baseline_metrics, 
                             confidence=0.95):
    """
    Statistical tests to detect significant drift
    """
    results = {}
    
    for metric_name in current_metrics.keys():
        current = current_metrics[metric_name]["values"]
        baseline = baseline_metrics[metric_name]["values"]
        
        # Two-sample t-test
        t_stat, p_value = stats.ttest_ind(current, baseline)
        
        # Effect size (Cohen's d)
        effect_size = (np.mean(current) - np.mean(baseline)) / \
                      np.sqrt((np.std(current)**2 + np.std(baseline)**2) / 2)
        
        # Drift detected if:
        # 1. Statistically significant (p < 0.05)
        # 2. Practically significant (|effect_size| > 0.2)
        drift_detected = (p_value < (1 - confidence)) and \
                        (abs(effect_size) > 0.2)
        
        results[metric_name] = {
            "drift_detected": drift_detected,
            "p_value": p_value,
            "effect_size": effect_size,
            "current_mean": np.mean(current),
            "baseline_mean": np.mean(baseline),
            "change_percent": ((np.mean(current) - np.mean(baseline)) / 
                              np.mean(baseline) * 100)
        }
    
    return results
```

---

## Response Playbook

### When Drift is Detected

#### Step 1: Immediate Assessment (15 minutes)

```bash
# 1. Verify the alert
python scripts/daily_drift_check.py --verify

# 2. Check recent changes
git log --since="7 days ago" --oneline

# 3. Review production metrics
python scripts/analyze_by_failure_mode.py \
    --metrics reports/prod_metrics_latest.json

# 4. Check external dependencies
curl https://api.woocommerce.com/status  # API status
curl https://status.openai.com/           # LLM status
```

**Decision Matrix:**
```
Critical Drift (>10% degradation):
  → Immediate incident response
  → Consider rolling back
  → Page on-call engineer

Significant Drift (5-10% degradation):
  → Create P1 ticket
  → Investigate within 4 hours
  → Prepare rollback plan

Minor Drift (<5% degradation):
  → Create P2 ticket
  → Investigate within 24 hours
  → Monitor closely
```

#### Step 2: Root Cause Analysis (1-2 hours)

**Investigation Checklist:**

```markdown
## Data Drift Investigation

- [ ] Query distribution changed?
  - Compare current vs baseline distribution
  - Check for seasonal patterns
  - Look for new query types

- [ ] Input quality degraded?
  - Check for malformed queries
  - Look for encoding issues
  - Verify preprocessing pipeline

- [ ] External data changed?
  - FAQ database updated?
  - Product catalog changed?
  - Pricing information current?

## Concept Drift Investigation

- [ ] Tool calling broken?
  - Test each tool individually
  - Check API credentials
  - Verify endpoints

- [ ] Retrieval degraded?
  - Test embedding search
  - Check index freshness
  - Verify context quality

- [ ] Response patterns changed?
  - Sample recent responses
  - Compare to baseline responses
  - Check for new failure modes

## Model Drift Investigation

- [ ] LLM behavior changed?
  - Check for API version changes
  - Test with fixed prompts
  - Compare to cached responses

- [ ] Latency increased?
  - Check token usage
  - Verify rate limits
  - Monitor API health

- [ ] Cost increased?
  - Check token consumption
  - Verify prompt length
  - Look for retry loops
```

#### Step 3: Fix Implementation

**Common Fixes:**

1. **Data Drift → Retrain/Fine-tune**
```bash
# Generate new training data from production queries
python scripts/generate_training_data.py \
    --source production \
    --days 30 \
    --output data/new_training_data.json

# Add to evaluation suite
pytest tests/integration/test_new_patterns.py
```

2. **Concept Drift → Update Tools/Retrieval**
```bash
# Refresh FAQ embeddings
python scripts/update_faq_embeddings.py

# Rebuild retrieval index
python scripts/rebuild_retrieval_index.py

# Test tool endpoints
python scripts/test_tool_endpoints.py --all
```

3. **Model Drift → Update Prompts/Config**
```python
# evals/config.py
# Adjust based on new LLM behavior

AGENT_CONFIG = {
    "model": "gpt-4o",  # Update model version
    "temperature": 0.7,  # Adjust if needed
    "max_tokens": 1500,  # Increase if responses truncated
    "system_prompt": UPDATED_PROMPT  # Refine prompt
}
```

4. **Feature Drift → Refresh Data Sources**
```bash
# Update product catalog
python scripts/sync_product_catalog.py

# Refresh knowledge base
python scripts/update_knowledge_base.py

# Rebuild embeddings
python scripts/rebuild_embeddings.py
```

#### Step 4: Validation (30 minutes)

```bash
# 1. Run full evaluation suite
pytest tests/ --maxfail=0

# 2. Run quality gates
python scripts/evaluate_quality_gates.py \
    --metrics reports/post_fix_metrics.json

# 3. Compare to baseline
python scripts/compare_evaluations.py \
    --baseline reports/baseline.json \
    --candidate reports/post_fix_metrics.json

# 4. Sample production queries
python scripts/test_production_sample.py --count 100
```

#### Step 5: Deploy Fix

```bash
# 1. Create feature branch
git checkout -b fix/drift-containment-rate

# 2. Commit changes
git add .
git commit -m "fix: Address containment drift

- Updated FAQ embeddings
- Refreshed product catalog
- Adjusted retrieval threshold
- Metrics improved from 78% to 84%"

# 3. Push and create PR
git push -u origin fix/drift-containment-rate

# 4. After approval, deploy
git checkout main
git merge fix/drift-containment-rate
git push

# 5. Deploy to production
# (Your deployment process)
```

#### Step 6: Monitor Post-Fix (24-48 hours)

```python
# Intensify monitoring after fix
def post_fix_monitoring():
    for hour in range(48):
        metrics = collect_metrics(last_hour=True)
        
        if metrics["containment_rate"] < target - 0.02:
            alert("Fix may not be working!")
            
        if hour % 4 == 0:  # Every 4 hours
            report = generate_drift_report(metrics)
            send_to_slack(report)
        
        time.sleep(3600)  # 1 hour
```

---

## Prevention Strategies

### 1. Continuous Evaluation

**Schedule:**
```yaml
Hourly:
  - Monitor error rates
  - Track latency P95
  - Check containment rate

Daily:
  - Run 50-query sample evaluation
  - Compare to baseline
  - Alert on drift

Weekly:
  - Full metric suite on 200 queries
  - Distribution analysis
  - Failure mode analysis

Monthly:
  - Complete baseline comparison
  - Statistical drift tests
  - Update baseline if stable
```

### 2. Canary Deployments

```python
# Deploy new version to 5% of traffic
CANARY_CONFIG = {
    "canary_version": "v2.1",
    "canary_percentage": 0.05,
    "metrics_to_track": [
        "containment_rate",
        "fcr_rate",
        "latency_p95",
        "error_rate"
    ],
    "success_criteria": {
        "containment_rate": ">= 0.83",  # Must match or beat baseline
        "error_rate": "<= 0.02",
        "latency_p95": "<= 3.0"
    },
    "duration": "24 hours",
    "auto_rollback": True
}

# Monitor canary
def monitor_canary():
    canary_metrics = collect_metrics(version="v2.1")
    baseline_metrics = collect_metrics(version="v2.0")
    
    comparison = compare_metrics_with_ci(
        canary_metrics,
        baseline_metrics
    )
    
    if comparison["significantly_worse"]:
        rollback_canary()
        alert("Canary failed, rolled back")
    elif comparison["significantly_better"]:
        promote_canary_to_100_percent()
```

### 3. Feature Flags

```python
# Enable/disable features without deployment
FEATURE_FLAGS = {
    "use_new_retrieval": {
        "enabled": 0.10,  # 10% of queries
        "description": "New semantic search",
        "metrics": ["faithfulness", "latency"]
    },
    "aggressive_containment": {
        "enabled": 0.05,
        "description": "Try harder to contain",
        "metrics": ["containment_rate", "fcr_rate"]
    }
}

# Track impact per flag
def evaluate_feature_flag(flag_name):
    with_flag = collect_metrics(flag=flag_name, enabled=True)
    without_flag = collect_metrics(flag=flag_name, enabled=False)
    
    return compare_metrics_with_ci(with_flag, without_flag)
```

### 4. Automated Retraining

```python
# Trigger retraining when drift detected
def drift_triggered_retraining():
    """
    Automatically retrain/fine-tune when drift exceeds threshold
    """
    drift_report = detect_drift()
    
    if drift_report["containment_drift"] > 0.05:  # 5% drop
        # 1. Collect recent production queries
        new_data = collect_production_queries(days=30)
        
        # 2. Generate ground truth
        labeled_data = human_label_sample(
            new_data, 
            sample_size=200
        )
        
        # 3. Add to evaluation suite
        add_to_test_suite(labeled_data)
        
        # 4. Trigger fine-tuning job (if applicable)
        job_id = trigger_fine_tuning(labeled_data)
        
        # 5. Evaluate new model
        new_model_metrics = evaluate_model(job_id)
        
        # 6. Compare to current
        if new_model_metrics["better"]:
            deploy_model(job_id)
        
        return job_id
```

### 5. Data Freshness Monitoring

```python
# Monitor data staleness
DATA_FRESHNESS_CONFIG = {
    "faq_database": {
        "max_age_days": 30,
        "check_frequency": "daily"
    },
    "product_catalog": {
        "max_age_days": 1,
        "check_frequency": "hourly"
    },
    "embeddings_index": {
        "max_age_days": 7,
        "check_frequency": "daily"
    }
}

def check_data_freshness():
    for source, config in DATA_FRESHNESS_CONFIG.items():
        last_update = get_last_update_time(source)
        age_days = (datetime.now() - last_update).days
        
        if age_days > config["max_age_days"]:
            alert(f"{source} is stale ({age_days} days old)")
            trigger_refresh(source)
```

---

## Tools & Automation

### 🆕 Drift Detection Implementation

**Status**: ✅ **FULLY IMPLEMENTED** (Tests ready to run locally!)

The repository now includes a complete drift detection system with:

#### Core Module: `evals/utils/drift_detection.py`
- **3 drift types**: Metric, Data (categorical/continuous), Model
- **4 severity levels**: None, Warning, Critical, Blocker
- **Statistical tests**: Chi-square, Kolmogorov-Smirnov, Jensen-Shannon divergence
- **Configurable thresholds**: DriftThresholds class

#### Production Scripts:

**1. Generate Baseline** (`scripts/generate_baseline.py`)
```bash
# From single evaluation
python scripts/generate_baseline.py \
  --input results/eval_latest.json \
  --output baselines/baseline_2024_01.json

# Aggregate multiple evaluations (robust)
python scripts/generate_baseline.py \
  --input-dir results/ \
  --output baselines/baseline_aggregated.json \
  --aggregate --days 7
```

**2. Check Drift** (`scripts/check_drift.py`)
```bash
# Compare against baseline
python scripts/check_drift.py \
  --baseline baselines/baseline_latest.json \
  --current results/eval_latest.json

# Custom thresholds
python scripts/check_drift.py \
  --baseline baselines/baseline.json \
  --current results/eval.json \
  --warning 0.03 --critical 0.07 --blocker 0.15

# CI/CD integration (exit codes)
python scripts/check_drift.py \
  --baseline baselines/baseline.json \
  --current results/eval.json \
  --fail-on-blocker

# Save detailed report
python scripts/check_drift.py \
  --baseline baselines/baseline.json \
  --current results/eval.json \
  --output results/drift_report.json
```

#### Test Suite: `tests/test_drift_detection.py`

**70+ test cases** covering:
- ✅ Metric drift (stable, warning, critical, blocker)
- ✅ Categorical distribution drift (Chi-square test)
- ✅ Continuous distribution drift (KS test)
- ✅ Edge cases (empty distributions, small samples)
- ✅ Full evaluation analysis
- ✅ Mixed severity scenarios

**Run tests locally:**
```bash
# All drift tests
pytest tests/test_drift_detection.py -v

# Specific test categories
pytest tests/test_drift_detection.py::TestMetricDrift -v
pytest tests/test_drift_detection.py::TestDataDriftCategorical -v

# With coverage
pytest tests/test_drift_detection.py \
  --cov=evals.utils.drift_detection \
  --cov-report=html
```

#### Demo: `examples/drift_detection_demo.py`
```bash
# Interactive demonstration of all drift types
python examples/drift_detection_demo.py
```

Shows 5 scenarios:
1. Metric drift (accuracy, latency)
2. Categorical data drift (query types)
3. Continuous data drift (query lengths)
4. Full evaluation analysis
5. Custom threshold configuration

### 1. Drift Detection Pipeline

```bash
# .github/workflows/drift_detection.yml
name: Production Drift Detection

on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours

jobs:
  detect-drift:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install scipy  # Required for drift detection
      
      - name: Generate baseline (if not exists)
        run: |
          if [ ! -f baselines/baseline_latest.json ]; then
            python scripts/generate_baseline.py \
              --input-dir results/ \
              --output baselines/baseline_latest.json \
              --aggregate --days 30
          fi
      
      - name: Run drift detection
        run: |
          python scripts/check_drift.py \
            --baseline baselines/baseline_latest.json \
            --current results/eval_latest.json \
            --output reports/drift_report.json \
            --fail-on-blocker
      
      - name: Alert if drift detected
        if: failure()
        uses: 8398a7/action-slack@v3
        with:
          status: ${{ job.status }}
          text: '⚠️ Production drift detected! Check report.'
          webhook_url: ${{ secrets.SLACK_WEBHOOK }}
      
      - name: Upload drift report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: drift-report
          path: reports/drift_report.json
```

### 2. Alerting Setup

```python
# scripts/alert_manager.py
"""
Central alerting for drift detection
"""
import requests
from enum import Enum

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

def send_alert(title, message, severity, metrics=None):
    """
    Send alert to multiple channels
    """
    # Slack
    send_slack_alert(title, message, severity)
    
    # PagerDuty (for critical only)
    if severity == AlertSeverity.CRITICAL:
        trigger_pagerduty(title, message, metrics)
    
    # JIRA (create ticket)
    create_jira_ticket(title, message, metrics)
    
    # Email
    send_email_alert(title, message, metrics)

def send_slack_alert(title, message, severity):
    """Send to Slack"""
    color = {
        AlertSeverity.INFO: "#36a64f",
        AlertSeverity.WARNING: "#ff9900",
        AlertSeverity.CRITICAL: "#ff0000"
    }[severity]
    
    payload = {
        "attachments": [{
            "color": color,
            "title": f"🚨 {title}",
            "text": message,
            "footer": "WooCommerce AI Support Monitor",
            "ts": int(time.time())
        }]
    }
    
    requests.post(SLACK_WEBHOOK_URL, json=payload)
```

### 3. Drift Dashboard

```python
# dashboard/pages/6_Drift_Monitor.py
"""
Real-time drift monitoring dashboard
"""
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Drift Monitor", layout="wide")

st.title("🎯 Production Drift Monitor")

# Time period selector
period = st.selectbox("Period", ["24h", "7d", "30d", "90d"])

# Load metrics
current = load_metrics(period)
baseline = load_baseline_metrics()

# Drift summary
st.header("Drift Summary")

drifts = detect_all_drifts(current, baseline)

col1, col2, col3 = st.columns(3)

with col1:
    critical = len([d for d in drifts if d["severity"] == "critical"])
    st.metric("Critical Drifts", critical, 
              delta=-critical if critical > 0 else 0,
              delta_color="inverse")

with col2:
    warnings = len([d for d in drifts if d["severity"] == "warning"])
    st.metric("Warnings", warnings)

with col3:
    st.metric("Overall Health", 
              "🟢 Healthy" if critical == 0 else "🔴 Degraded")

# Detailed metrics
st.header("Metrics Over Time")

for metric_name in ["containment_rate", "fcr_rate", "latency_p95"]:
    fig = create_drift_chart(metric_name, current, baseline)
    st.plotly_chart(fig, use_container_width=True)

# Alert log
st.header("Recent Alerts")
alerts = load_recent_alerts(limit=10)
st.dataframe(alerts)
```

---

## Implementation Checklist

### Week 1: Setup Monitoring
- [ ] Add drift detection to daily evaluation
- [ ] Set up LangSmith production project
- [ ] Create Slack alerts channel
- [ ] Configure baseline metrics

### Week 2: Implement Detection
- [ ] Build drift detection script
- [ ] Add statistical tests
- [ ] Create drift dashboard page
- [ ] Set alert thresholds

### Week 3: Response Automation
- [ ] Document response playbook
- [ ] Create JIRA ticket templates
- [ ] Build automated rollback
- [ ] Test canary deployments

### Week 4: Prevention
- [ ] Schedule continuous evaluation
- [ ] Implement feature flags
- [ ] Set up data freshness checks
- [ ] Create monthly drift reports

---

## Key Takeaways

1. **Monitor Continuously**: Daily checks catch drift early
2. **Use Statistics**: Confidence intervals show significance
3. **Automate Response**: Pre-defined playbook saves time
4. **Prevent Proactively**: Canaries and flags reduce risk
5. **Keep Baseline Updated**: Monthly refresh as you improve

**Remember**: Drift is normal. The goal is to detect and respond quickly, not to eliminate it entirely.

---

## Additional Resources

- [LangSmith Monitoring Guide](https://docs.smith.langchain.com/)
- [Confidence Intervals in Production](../confidence_intervals/README.md)
- [Quality Gates Guide](QUALITY_GATES_GUIDE.md)
- [Statistical Testing Reference](https://docs.scipy.org/doc/scipy/reference/stats.html)

---

## 🧪 Testing the Drift Detection System

### Local Testing (No Production Required!)

**1. Install Dependencies**
```bash
pip install scipy  # Required for statistical tests
```

**2. Run Test Suite**
```bash
# All drift tests (70+ test cases)
pytest tests/test_drift_detection.py -v

# Expected output: All tests pass ✅
# Test categories:
#   - Metric drift detection
#   - Chi-square tests
#   - Kolmogorov-Smirnov tests
#   - Distribution distance
#   - Categorical drift
#   - Continuous drift
#   - Evaluation analysis
#   - Drift summaries
```

**3. Try the Demo**
```bash
# Interactive demonstration
python examples/drift_detection_demo.py

# Shows 5 real scenarios:
# ✅ Metric drift (stable vs degraded)
# ✅ Categorical shifts (query distribution changes)
# ✅ Continuous drift (numerical data shifts)
# ✅ Full evaluation comparison
# ✅ Custom threshold examples
```

**4. Test with Mock Data**
```bash
# Generate test baseline
python scripts/generate_baseline.py \
  --input examples/mock_eval_baseline.json \
  --output baselines/test_baseline.json

# Simulate drift
python scripts/check_drift.py \
  --baseline baselines/test_baseline.json \
  --current examples/mock_eval_drifted.json
```

### What Gets Tested

| Test Category | Coverage | Test Count |
|--------------|----------|------------|
| Metric Drift | 8 tests | Stable, improvement, warning, critical, blocker |
| Chi-Square Test | 5 tests | Identical, similar, different, new categories |
| KS Test | 4 tests | Identical, similar, different, small samples |
| Distribution Distance | 4 tests | Identical to completely different |
| Categorical Drift | 3 tests | Stable, warning, severe |
| Continuous Drift | 3 tests | Stable, warning, severe |
| Evaluation Analysis | 4 tests | Single/multiple metric drift, per-mode |
| Drift Summary | 5 tests | None, warning, critical, blocker, mixed |

**All tests can run locally without any production environment!**

---

**Questions? Issues?**

Create a ticket: https://github.com/tnrajesh/woocommerce-support-agent-evals/issues

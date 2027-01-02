# Reporting Options - Complete Guide

All available options for sharing evaluation results with stakeholders.

---

## 📊 Available Reporting Tools

### 1. ⭐ Streamlit Dashboard (NEW - Recommended)

**Best for**: Real-time stakeholder visibility, interactive exploration, interviews

**Features**:
- 5 interactive pages (Overview, Metrics, Test Results, LangSmith, Export)
- 12 metrics visualization with charts
- Test results drill-down by category/layer
- LangSmith integration links
- Export to JSON/HTML

**How to use**:
```bash
# Install
pip install streamlit plotly

# Launch
streamlit run dashboard/app.py

# Access at http://localhost:8501
```

**Deployment**:
- **Local**: Instant, free
- **Streamlit Cloud**: Free hosting, share URL with stakeholders
- **Docker**: Production-ready containerization
- **Cloud providers**: AWS/GCP/Azure for enterprise

**Documentation**: [docs/guides/DASHBOARD_GUIDE.md](../guides/DASHBOARD_GUIDE.md)

**Pros**:
- ✅ Interactive and beautiful
- ✅ No installation needed (just URL)
- ✅ Real-time updates
- ✅ Stakeholder-friendly
- ✅ Free hosting available
- ✅ Interview-impressive

**Cons**:
- Requires Python/streamlit running
- Need to regenerate metrics after tests

---

### 2. 🔗 LangSmith Dashboards

**Best for**: Real-time tracing, experiments, production monitoring

**Features**:
- **Evaluation traces** (woo-evals-test project)
  - Metrics evaluation results
  - Test execution traces
  - Experiment comparisons
- **Agent traces** (woo-support-agent project)
  - Agent's internal operations (5 layers)
  - Prompts and tool calls
  - Performance metrics
- **Linked tracing** via run_id
- Real-time monitoring and alerts
- Cost tracking

**How to use**:
1. Sign up: https://smith.langchain.com
2. Add LANGCHAIN_API_KEY to .env
3. Run: `python scripts/langsmith_setup.py`
4. Access dashboards online

**Documentation**: [docs/implementation/LANGSMITH_IMPLEMENTATION_COMPLETE.md](../implementation/LANGSMITH_IMPLEMENTATION_COMPLETE.md)

**Pros**:
- ✅ Real-time tracing
- ✅ Automatic capture
- ✅ Experiment tracking
- ✅ Production monitoring
- ✅ Beautiful UI

**Cons**:
- Requires LangSmith account
- Learning curve for new users
- Cost at scale (free tier available)

---

### 3. 📄 Custom HTML Reports

**Best for**: Email sharing, offline viewing, archival

**Features**:
- Professional HTML report with all metrics
- Tables, charts, and summaries
- Self-contained (no external dependencies)
- Print-friendly for PDF export

**How to generate**:
```bash
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html
```

**Output**: `reports/evaluation_report.html`

**How to share**:
- Email as attachment
- Host on web server
- Print to PDF
- Archive for compliance

**Documentation**: `evals/pipelines/report_generator.py`

**Pros**:
- ✅ Self-contained
- ✅ No dependencies
- ✅ Email-friendly
- ✅ Permanent record
- ✅ Printable

**Cons**:
- Static (no interactivity)
- Need to regenerate for updates
- No drill-down capability

---

### 4. 📊 pytest HTML Reports

**Best for**: Developer-focused test results

**Features**:
- Standard pytest-html output
- Test-by-test results
- Stack traces for failures
- Duration tracking

**How to generate**:
```bash
pytest tests/ --html=reports/pytest_report.html --self-contained-html
```

**Output**: `reports/pytest_report.html`

**Documentation**: https://pytest-html.readthedocs.io/

**Pros**:
- ✅ Standard pytest output
- ✅ Detailed test info
- ✅ Self-contained
- ✅ No extra setup

**Cons**:
- Developer-focused (not stakeholder-friendly)
- No metrics aggregation
- Less visual

---

### 5. 📈 pytest Coverage Reports

**Best for**: Code coverage tracking

**Features**:
- Line-by-line coverage
- HTML report with source code
- Coverage percentage by file/module
- Uncovered lines highlighted

**How to generate**:
```bash
pytest tests/ --cov=evals --cov-report=html
```

**Output**: `reports/coverage/index.html`

**Documentation**: https://coverage.readthedocs.io/

**Pros**:
- ✅ Detailed coverage
- ✅ Source code view
- ✅ Industry standard
- ✅ CI/CD integration

**Cons**:
- Coverage only (no test results)
- Developer-focused

---

### 6. 📋 JSON Reports

**Best for**: Machine-readable data, integrations, programmatic access

**Features**:
- Complete test results in JSON
- Metrics aggregated
- Timestamps and metadata
- Easy to parse

**How to generate**:
```bash
# pytest JSON report
pytest tests/ --json-report --json-report-file=reports/pytest_report.json

# Aggregated metrics JSON
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json
```

**Outputs**:
- `reports/pytest_report.json` - Detailed test results
- `reports/aggregated_metrics.json` - Aggregated metrics

**Pros**:
- ✅ Machine-readable
- ✅ Easy to integrate
- ✅ Programmatic access
- ✅ CI/CD friendly

**Cons**:
- Not human-readable
- Requires parsing/visualization

---

## 🎯 Recommendation by Stakeholder Type

### For Executives
**Recommended**: Streamlit Dashboard (Overview page)

**Why**: High-level metrics, visual, no installation needed

**Alternative**: Custom HTML report (email attachment)

### For Product Managers
**Recommended**: Streamlit Dashboard (all pages)

**Why**: Interactive drill-down, metrics analysis, trend tracking

**Alternative**: LangSmith dashboards (real-time monitoring)

### For QA Engineers
**Recommended**: pytest HTML reports + Streamlit Dashboard

**Why**: Detailed test results + high-level overview

**Alternative**: pytest JSON reports (programmatic analysis)

### For Developers
**Recommended**: LangSmith traces + pytest reports

**Why**: Detailed traces, stack traces, debug info

**Alternative**: Local dashboard for quick checks

### For Compliance/Auditors
**Recommended**: Custom HTML report (PDF export)

**Why**: Permanent record, self-contained, no dependencies

**Alternative**: JSON reports (machine-readable proof)

---

## 📅 Reporting Workflow Recommendations

### Daily Development

```bash
# Run tests
pytest tests/ --json-report

# Quick check in Streamlit
streamlit run dashboard/app.py
```

### Weekly Stakeholder Updates

```bash
# Full test suite
pytest tests/ --json-report --cov=evals --cov-report=html

# Generate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html

# Share Streamlit URL or email HTML report
```

### Release Validation

```bash
# Full suite with all reports
pytest tests/ \
  --json-report \
  --html=reports/pytest_report.html \
  --cov=evals \
  --cov-report=html

# Generate all reports
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html

# Launch dashboard for team review
streamlit run dashboard/app.py

# Export PDF for compliance
# (Open HTML report in browser → Print → Save as PDF)
```

### Continuous Monitoring

```bash
# Set up CI/CD to run after every commit
# Deploy Streamlit dashboard to cloud
# Stakeholders check dashboard URL anytime
# Automated LangSmith monitoring with alerts
```

---

## 🔄 Integration with CI/CD

### GitHub Actions Example

```yaml
# .github/workflows/ci.yml

- name: Run tests with reports
  run: |
    pytest tests/ \
      --json-report \
      --json-report-file=reports/pytest_report.json \
      --html=reports/pytest_report.html \
      --cov=evals \
      --cov-report=html

- name: Generate aggregated metrics
  run: |
    python -m evals.pipelines.report_generator \
      --input-dir reports \
      --output reports/aggregated_metrics.json \
      --output-html reports/evaluation_report.html

- name: Upload reports as artifacts
  uses: actions/upload-artifact@v3
  with:
    name: evaluation-reports
    path: reports/

- name: Comment on PR with metrics
  # Use aggregated_metrics.json to post comment
```

---

## 📤 Sharing Options Comparison

| Method | Installation | Real-time | Interactive | Cost | Best For |
|--------|-------------|-----------|-------------|------|----------|
| **Streamlit Dashboard** | Browser only | Yes | Yes | Free* | Stakeholders, interviews |
| **LangSmith** | Browser only | Yes | Yes | Free tier | Engineers, monitoring |
| **HTML Report** | None | No | No | Free | Email, archival |
| **pytest HTML** | None | No | Limited | Free | Developers |
| **JSON** | Parser needed | No | No | Free | Integrations |

*Free on Streamlit Cloud

---

## 💡 Best Practices

### For Stakeholders

1. **Weekly cadence**: Share dashboard URL every Monday
2. **Add context**: Include notes about specific changes
3. **Highlight trends**: Call out improvements or regressions
4. **Archive PDFs**: Export HTML to PDF for permanent records

### For Development

1. **Run locally**: Use Streamlit dashboard for quick checks
2. **Check coverage**: Aim for >80% code coverage
3. **Review traces**: Use LangSmith for debugging
4. **Automate**: Set up CI/CD to generate reports automatically

### For Interviews

1. **Have dashboard running**: Show live during interview
2. **Explain choices**: Why you chose each reporting method
3. **Show customization**: Add a page live to demonstrate ease
4. **Highlight integration**: Connect to LangSmith traces

---

## 🚀 Quick Commands Reference

```bash
# Streamlit Dashboard
streamlit run dashboard/app.py

# Quick launch (with test data generation)
python scripts/run_dashboard.py

# Custom HTML Report
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output-html reports/evaluation_report.html

# pytest HTML Report
pytest tests/ --html=reports/pytest_report.html --self-contained-html

# Coverage Report
pytest tests/ --cov=evals --cov-report=html

# JSON Reports
pytest tests/ --json-report --json-report-file=reports/pytest_report.json

# All reports at once
pytest tests/ \
  --json-report \
  --html=reports/pytest_report.html \
  --cov=evals \
  --cov-report=html && \
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html
```

---

## ❓ FAQ

**Q: Which reporting method should I use?**  
A: For stakeholders: Streamlit Dashboard. For developers: pytest reports + LangSmith. For compliance: HTML/PDF exports.

**Q: Can I use multiple methods?**  
A: Yes! Use all of them. They complement each other.

**Q: How often should I update reports?**  
A: After every test run. Streamlit and LangSmith update automatically.

**Q: Can I password-protect the dashboard?**  
A: Yes, via Streamlit Cloud authentication or cloud provider auth.

**Q: Which is best for interviews?**  
A: Streamlit Dashboard - it's visual, interactive, and impressive.

**Q: Can I customize the reports?**  
A: Yes, all reports are customizable. Streamlit is easiest to modify.

---

## 📚 Documentation Links

- **Streamlit Dashboard**: [docs/guides/DASHBOARD_GUIDE.md](../guides/DASHBOARD_GUIDE.md)
- **LangSmith Integration**: [docs/implementation/LANGSMITH_IMPLEMENTATION_COMPLETE.md](../implementation/LANGSMITH_IMPLEMENTATION_COMPLETE.md)
- **Report Generator**: `evals/pipelines/report_generator.py`
- **Dashboard Implementation**: [docs/implementation/DASHBOARD_IMPLEMENTATION.md](../implementation/DASHBOARD_IMPLEMENTATION.md)

---

**Choose the right reporting method for your audience and use case!** 🎯

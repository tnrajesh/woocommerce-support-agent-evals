# Streamlit Dashboard for Stakeholder Reporting

Interactive dashboard for viewing evaluation results, metrics, and trends.

## Features

### 📊 Overview Page
- Key metrics summary (tests, pass rate, duration)
- Test results breakdown (pie chart)
- Metrics summary table with pass/fail status

### 📈 Metrics Dashboard
- 12 metrics visualization (6 Custom + 6 DeepEval)
- Actual vs Target comparison charts
- Individual metric cards with progress bars
- DeepEval safety & CX metrics section

### 🧪 Test Results
- Results by Category (core_tasks, multi_turn, edge_cases, etc.)
- Results by Layer (Layer 1-5)
- Interactive charts and tables
- Pass rate visualizations

### 🔗 LangSmith Integration
- Links to LangSmith dashboards
- Explanation of trace linking
- Experiments and monitoring info
- Setup instructions

### 📥 Export Reports
- Download JSON metrics
- Generate HTML reports
- CSV export (coming soon)

---

## Quick Start

### 1. Install Dependencies

```bash
# From project root
pip install streamlit pandas plotly

# Or install from dashboard requirements
pip install -r dashboard/requirements.txt
```

### 2. Generate Test Data

```bash
# Run tests and generate reports
pytest tests/ --json-report --json-report-file=reports/pytest_report.json

# Aggregate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html
```

### 3. Launch Dashboard

```bash
# From project root
streamlit run dashboard/app.py

# Dashboard will open at http://localhost:8501
```

---

## Usage

### For Stakeholders

**Share the dashboard URL** with stakeholders:
1. Run dashboard on your machine or server
2. Share the URL (e.g., `http://yourserver:8501`)
3. Stakeholders can view results without installing anything

**Export options**:
- Download JSON metrics from Export page
- Generate HTML report for email sharing
- Take screenshots for presentations

### For Development

**Update data**:
```bash
# Run tests
pytest tests/ --json-report --json-report-file=reports/pytest_report.json

# Regenerate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json

# Refresh dashboard (auto-reloads)
```

**Customize dashboard**:
- Edit `dashboard/app.py`
- Add new pages in sidebar
- Customize charts and visualizations
- Streamlit auto-reloads on save

---

## Dashboard Pages

### 1. Overview
**Purpose**: High-level summary for executives

**What it shows**:
- Total tests, pass rate, duration
- Test results pie chart
- Metrics summary table with pass/fail

**Audience**: Executives, managers, stakeholders

### 2. Metrics Dashboard
**Purpose**: Detailed metrics analysis

**What it shows**:
- All 12 metrics with values and targets
- Actual vs Target comparison charts
- Individual metric progress bars
- Custom + DeepEval metrics breakdown

**Audience**: Product managers, QA leads, engineers

### 3. Test Results
**Purpose**: Drill-down into test execution

**What it shows**:
- Results by category (6 categories)
- Results by layer (5 layers)
- Pass rates and durations
- Interactive charts

**Audience**: QA engineers, developers

### 4. LangSmith Integration
**Purpose**: Real-time observability info

**What it shows**:
- LangSmith dashboard links
- Trace linking explanation
- Experiments and monitoring
- Setup instructions

**Audience**: Engineers, DevOps

### 5. Export Reports
**Purpose**: Download and share results

**What it shows**:
- JSON download button
- HTML report generation
- CSV export (coming soon)

**Audience**: All stakeholders

---

## Deployment Options

### Option 1: Local (Development)
```bash
streamlit run dashboard/app.py
# Access at http://localhost:8501
```

### Option 2: Streamlit Cloud (Free Hosting)
1. Push repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect GitHub repo
4. Deploy `dashboard/app.py`
5. Share public URL with stakeholders

### Option 3: Docker (Production)
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt
RUN pip install -r dashboard/requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Option 4: Cloud Run / AWS / Azure
Deploy as containerized app on cloud providers for secure, scalable hosting.

---

## Screenshots

### Overview Page
![Overview](../docs/images/dashboard-overview.png)
*High-level metrics and test results summary*

### Metrics Dashboard
![Metrics](../docs/images/dashboard-metrics.png)
*Detailed metrics with actual vs target comparison*

### Test Results
![Results](../docs/images/dashboard-results.png)
*Drill-down by category and layer*

---

## Customization

### Add New Page

```python
# In app.py

def render_custom_page(metrics):
    """Render custom page"""
    st.title("📊 Custom Analysis")
    
    # Your custom content here
    st.write("Custom analysis content")

# Add to sidebar
page = st.sidebar.radio(
    "Select Page",
    ["Overview", "Metrics Dashboard", "Test Results", "Custom Page", ...]
)

# Add to main
if page == "Custom Page":
    render_custom_page(metrics)
```

### Customize Charts

```python
# Example: Change colors
fig = px.bar(
    df,
    x='Category',
    y='Passed',
    color_discrete_sequence=['#1f77b4']  # Custom color
)
```

### Add Filters

```python
# Example: Filter by date range
start_date = st.sidebar.date_input("Start Date")
end_date = st.sidebar.date_input("End Date")

# Filter data
filtered_data = data[(data['date'] >= start_date) & (data['date'] <= end_date)]
```

---

## Troubleshooting

### Dashboard won't start
```bash
# Check Streamlit installation
streamlit --version

# Reinstall if needed
pip install --upgrade streamlit
```

### No data showing
```bash
# Ensure metrics file exists
ls reports/aggregated_metrics.json

# Generate if missing
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json
```

### Port already in use
```bash
# Use different port
streamlit run dashboard/app.py --server.port=8502
```

---

## Best Practices

### For Stakeholders
1. **Schedule reports**: Run tests and regenerate dashboard daily/weekly
2. **Share URL**: Deploy to Streamlit Cloud for easy access
3. **Export PDFs**: Use browser print-to-PDF for permanent records
4. **Add context**: Include notes about specific test runs

### For Interviews
1. **Live demo**: Show dashboard during interviews
2. **Explain choices**: Why Streamlit? (Fast, interactive, professional)
3. **Customization**: Show how easy it is to add new pages
4. **Integration**: Highlight LangSmith connection

---

## FAQ

**Q: Can stakeholders edit the dashboard?**  
A: No, it's read-only. Only you can update by re-running tests.

**Q: How often should I update the dashboard?**  
A: After each test run. Data updates automatically when metrics file changes.

**Q: Can I password-protect it?**  
A: Yes, deploy to Streamlit Cloud with authentication or use cloud provider auth.

**Q: Does it work offline?**  
A: Yes, runs locally. No internet needed except for deploying to cloud.

**Q: Can I embed charts in presentations?**  
A: Yes, download chart images or take screenshots.

---

## Support

- **Documentation**: See main [README.md](../README.md)
- **Issues**: Report bugs in GitHub Issues
- **Streamlit Docs**: [docs.streamlit.io](https://docs.streamlit.io)

---

**Built with ❤️ for stakeholder transparency and data-driven decisions**

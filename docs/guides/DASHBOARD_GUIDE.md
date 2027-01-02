# Streamlit Dashboard Guide

Complete guide to using the interactive Streamlit dashboard for stakeholder reporting.

## Overview

The Streamlit dashboard provides an interactive, web-based interface for viewing evaluation results, metrics, and trends. Perfect for sharing with stakeholders who want real-time visibility into AI agent quality.

---

## Why Streamlit?

✅ **Easy to share** - Just a URL, no installation needed  
✅ **Interactive** - Stakeholders can filter and explore data  
✅ **Professional** - Clean, modern UI  
✅ **Fast** - Built in ~200 lines of Python  
✅ **Free hosting** - Deploy to Streamlit Cloud for free  
✅ **Interview impressive** - Shows full-stack thinking  

---

## Quick Start

### 1. Install Dependencies

```bash
# Option 1: Install all dependencies
pip install -r requirements.txt

# Option 2: Install dashboard only
pip install streamlit plotly pandas
```

### 2. Generate Test Data

```bash
# Run tests with JSON report
pytest tests/ --json-report --json-report-file=reports/pytest_report.json -v

# Aggregate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json \
  --output-html reports/evaluation_report.html
```

### 3. Launch Dashboard

```bash
# Option 1: Launch directly
streamlit run dashboard/app.py

# Option 2: Use helper script
python scripts/run_dashboard.py

# Dashboard opens at http://localhost:8501
```

---

## Dashboard Pages

### 📊 Overview Page

**Purpose**: Executive summary  
**Audience**: Stakeholders, managers, executives

**Features**:
- Key metrics cards (total tests, pass rate, duration)
- Test results pie chart (passed/failed/skipped)
- Metrics summary table with pass/fail status
- Overall health snapshot

**Use Case**: Quick status check, stakeholder updates, executive presentations

### 📈 Metrics Dashboard

**Purpose**: Detailed metrics analysis  
**Audience**: Product managers, QA leads, engineers

**Features**:
- All 12 metrics with actual vs target
- Custom metrics section (6 metrics)
- DeepEval metrics section (6 metrics)
- Interactive bar charts
- Progress bars for each metric
- Color-coded status indicators

**Use Case**: Deep-dive into quality metrics, identify trends, compare against targets

### 🧪 Test Results

**Purpose**: Test execution details  
**Audience**: QA engineers, developers

**Features**:
- Results by Category (6 categories)
  - Core Tasks, Multi-Turn, Edge Cases, Guardrails, Multilang, Store Types
- Results by Layer (5 layers)
  - Layer 1-5 with pass rates
- Interactive charts and tables
- Duration tracking
- Pass rate visualizations

**Use Case**: Debug failed tests, analyze test coverage, identify problematic areas

### 🔗 LangSmith Integration

**Purpose**: Real-time observability info  
**Audience**: Engineers, DevOps

**Features**:
- Links to LangSmith dashboards
- Explanation of evaluation vs agent tracing
- Trace linking architecture
- Experiments and monitoring info
- Setup instructions

**Use Case**: Navigate to detailed traces, understand observability setup, troubleshoot issues

### 📥 Export Reports

**Purpose**: Download and share results  
**Audience**: All stakeholders

**Features**:
- JSON download (machine-readable)
- HTML report generation (shareable via email)
- CSV export (coming soon)
- Copy-paste friendly data

**Use Case**: Share results via email, archive reports, import to other tools

---

## Deployment Options

### Option 1: Local Development

**Best for**: Development, testing, quick demos

```bash
streamlit run dashboard/app.py
# Access at http://localhost:8501
```

**Pros**:
- Instant startup
- No deployment needed
- Easy debugging

**Cons**:
- Only accessible on your machine
- Requires keeping terminal open

### Option 2: Streamlit Cloud (Recommended)

**Best for**: Sharing with stakeholders, permanent hosting, interviews

**Steps**:
1. Push repo to GitHub (make it public or give access)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click "New app"
5. Select your repo and `dashboard/app.py`
6. Click "Deploy"
7. Share the URL with stakeholders

**Pros**:
- ✅ Free hosting
- ✅ Automatic updates when you push to GitHub
- ✅ HTTPS by default
- ✅ No maintenance
- ✅ Professional URL (e.g., `yourapp.streamlit.app`)

**Cons**:
- Public by default (unless you pay for private hosting)
- Limited resources on free tier

### Option 3: Docker Container

**Best for**: Production deployment, internal hosting, custom infrastructure

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

CMD ["streamlit", "run", "dashboard/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
# Build and run
docker build -t woo-eval-dashboard .
docker run -p 8501:8501 woo-eval-dashboard
```

**Pros**:
- Consistent environment
- Easy to deploy anywhere
- Scalable

**Cons**:
- Requires Docker knowledge
- More complex setup

### Option 4: Cloud Providers

**Best for**: Enterprise, high-traffic, secured access

**AWS**:
- Deploy to ECS/Fargate
- Use ALB for load balancing
- Integrate with Cognito for auth

**Google Cloud**:
- Deploy to Cloud Run
- Use Cloud Load Balancing
- Integrate with Identity Platform

**Azure**:
- Deploy to Azure Container Instances
- Use Application Gateway
- Integrate with Azure AD

**Pros**:
- Enterprise-grade security
- Scalability
- Custom domain
- Authentication built-in

**Cons**:
- Costs money
- More complex setup
- Requires cloud expertise

---

## Sharing with Stakeholders

### Option A: Share URL (Recommended)

1. Deploy to Streamlit Cloud
2. Share URL: `https://yourapp.streamlit.app`
3. Stakeholders access via browser
4. No installation needed

**Perfect for**: Remote teams, executives, non-technical stakeholders

### Option B: Email HTML Report

1. Generate HTML report:
   ```bash
   python -m evals.pipelines.report_generator \
     --input-dir reports \
     --output reports/aggregated_metrics.json \
     --output-html reports/evaluation_report.html
   ```

2. Email `reports/evaluation_report.html`

**Perfect for**: One-time updates, archived records, offline viewing

### Option C: Screenshots

1. Open dashboard
2. Take screenshots of key pages
3. Add to presentation deck

**Perfect for**: Presentations, status updates, documentation

### Option D: PDF Export

1. Open dashboard in browser
2. Print to PDF (Ctrl/Cmd + P → Save as PDF)
3. Share PDF

**Perfect for**: Formal reports, compliance, permanent records

---

## Customization

### Add New Page

```python
# In dashboard/app.py

def render_custom_page(metrics):
    """Render your custom page"""
    st.title("📊 Custom Analysis")
    
    # Add your visualizations
    st.subheader("Custom Chart")
    fig = px.bar(...)
    st.plotly_chart(fig)

# Add to sidebar navigation
page = st.sidebar.radio(
    "Select Page",
    ["Overview", "Metrics Dashboard", "Custom Page", ...]
)

# Add to page router
if page == "Custom Page":
    render_custom_page(metrics)
```

### Customize Charts

```python
# Change colors
fig = px.bar(
    df,
    x='Category',
    y='Passed',
    color_discrete_sequence=['#1f77b4', '#ff7f0e']  # Custom colors
)

# Change layout
fig.update_layout(
    title="Custom Title",
    height=600,
    showlegend=True
)
```

### Add Filters

```python
# Date range filter
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date")
with col2:
    end_date = st.date_input("End Date")

# Category filter
selected_categories = st.multiselect(
    "Select Categories",
    options=['core_task', 'multi_turn', 'edge_case']
)

# Apply filters
filtered_data = data[
    (data['date'] >= start_date) &
    (data['date'] <= end_date) &
    (data['category'].isin(selected_categories))
]
```

### Add Real-time Updates

```python
# Auto-refresh every 5 minutes
import time

refresh_interval = st.sidebar.number_input(
    "Refresh interval (seconds)",
    min_value=30,
    max_value=3600,
    value=300
)

# Add refresh button
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

# Or auto-refresh
if st.sidebar.checkbox("Auto-refresh"):
    time.sleep(refresh_interval)
    st.rerun()
```

---

## Troubleshooting

### Dashboard Won't Start

**Problem**: `streamlit: command not found`

**Solution**:
```bash
pip install streamlit
# or
pip install -r requirements.txt
```

### No Data Showing

**Problem**: "No metrics data found" error

**Solution**:
```bash
# Run tests first
pytest tests/ --json-report --json-report-file=reports/pytest_report.json

# Generate metrics
python -m evals.pipelines.report_generator \
  --input-dir reports \
  --output reports/aggregated_metrics.json
```

### Port Already in Use

**Problem**: Port 8501 already in use

**Solution**:
```bash
# Use different port
streamlit run dashboard/app.py --server.port=8502

# Or kill existing process
# On Windows:
netstat -ano | findstr :8501
taskkill /PID <pid> /F

# On Mac/Linux:
lsof -ti:8501 | xargs kill -9
```

### Dashboard Loads Slowly

**Problem**: Dashboard takes long to load

**Solution**:
```python
# Add caching to expensive operations
@st.cache_data
def load_data():
    # Your data loading code
    return data

# Use smaller datasets for development
if st.sidebar.checkbox("Use sample data"):
    data = data.sample(100)
```

### Charts Not Displaying

**Problem**: Charts show as blank

**Solution**:
```bash
# Update plotly
pip install --upgrade plotly

# Clear cache
rm -rf ~/.streamlit/cache
```

---

## Best Practices

### Performance

1. **Cache expensive operations**:
   ```python
   @st.cache_data
   def load_metrics():
       # Expensive operation
       return metrics
   ```

2. **Use sample data for development**:
   ```python
   if st.sidebar.checkbox("Sample mode"):
       data = data.sample(100)
   ```

3. **Lazy load data**:
   ```python
   # Only load when needed
   if page == "Detailed Analysis":
       detailed_data = load_detailed_data()
   ```

### Security

1. **Don't commit secrets**:
   - Use `.streamlit/secrets.toml` for API keys
   - Add to `.gitignore`

2. **Validate inputs**:
   ```python
   if uploaded_file:
       if uploaded_file.type != "application/json":
           st.error("Invalid file type")
           return
   ```

3. **Use authentication** (Streamlit Cloud):
   - Enable in deployment settings
   - Restrict access to specific emails

### User Experience

1. **Add loading indicators**:
   ```python
   with st.spinner("Loading data..."):
       data = load_data()
   ```

2. **Show progress bars**:
   ```python
   progress = st.progress(0)
   for i in range(100):
       progress.progress(i + 1)
   ```

3. **Use expanders for details**:
   ```python
   with st.expander("Show details"):
       st.write("Detailed content")
   ```

4. **Add tooltips**:
   ```python
   st.metric(
       label="Pass Rate",
       value="87%",
       help="Percentage of tests that passed"
   )
   ```

---

## Interview Talking Points

### Why Streamlit?

> "I chose Streamlit for stakeholder reporting because it's:
> - **Fast to build** - Built entire dashboard in ~4 hours
> - **Easy to share** - Just a URL, no installation needed
> - **Interactive** - Stakeholders can explore data themselves
> - **Professional** - Clean, modern UI that's presentation-ready
> - **Free hosting** - Streamlit Cloud makes it accessible 24/7"

### Technical Decisions

> "The dashboard reads aggregated metrics from JSON files generated by pytest.
> This separation keeps the testing framework independent from reporting.
> I could swap Streamlit for any other UI without touching test code."

### Customization

> "Adding new pages is trivial - just define a render function and add it to
> the sidebar. I can customize charts, add filters, and even add real-time
> updates with just a few lines of code."

### Integration

> "The dashboard integrates with LangSmith by providing direct links to traces.
> Stakeholders can see high-level metrics here, then drill down to detailed
> traces in LangSmith if they need more context."

---

## Examples

### Example 1: Weekly Status Report

**Use Case**: Weekly update to stakeholders

**Process**:
1. Run tests on Friday
2. Generate metrics
3. Share dashboard URL in email
4. Include key takeaways

**Email Template**:
```
Subject: Weekly Evaluation Report - Week of [Date]

Hi team,

This week's evaluation results are available at:
https://yourapp.streamlit.app

Key highlights:
✅ Pass rate: 92% (up 3% from last week)
✅ All critical metrics passing
⚠️ Edge cases showing 2% regression (investigating)

Detailed results available in the dashboard.

Best,
[Your name]
```

### Example 2: Release Validation

**Use Case**: Validate before production release

**Process**:
1. Run full test suite against staging
2. Generate dashboard
3. Review with team
4. Export PDF for compliance

**Checklist**:
- [ ] All tests passing
- [ ] All metrics above target
- [ ] No regressions vs baseline
- [ ] LangSmith traces reviewed
- [ ] PDF report archived

### Example 3: Interview Demo

**Use Case**: Show during interview

**Process**:
1. Open dashboard live
2. Walk through each page
3. Explain design decisions
4. Show customization ease

**Demo Script**:
1. **Overview** (1 min) - "Here's the executive summary"
2. **Metrics** (2 min) - "12 metrics tracking quality and safety"
3. **Test Results** (1 min) - "Drill down by category and layer"
4. **LangSmith** (1 min) - "Integrated observability"
5. **Questions** - Be ready to explain technical choices

---

## FAQ

**Q: Can stakeholders edit the dashboard?**  
A: No, it's read-only. Only you can update data by re-running tests.

**Q: How often should I update?**  
A: After each test run. Data auto-refreshes when metrics file changes.

**Q: Can I password-protect it?**  
A: Yes, via Streamlit Cloud authentication or cloud provider auth.

**Q: Does it work offline?**  
A: Yes, runs locally. Internet only needed for cloud deployment.

**Q: Can I add my company logo?**  
A: Yes, add image to sidebar with `st.sidebar.image("logo.png")`.

**Q: How do I track historical trends?**  
A: Store metrics JSON files with timestamps, load and chart over time.

**Q: Can multiple people view simultaneously?**  
A: Yes, Streamlit handles concurrent users.

**Q: Is it mobile-friendly?**  
A: Yes, Streamlit is responsive by default.

---

## Next Steps

1. ✅ **Try it locally**: `streamlit run dashboard/app.py`
2. ✅ **Customize**: Add your own pages and charts
3. ✅ **Deploy**: Share with stakeholders via Streamlit Cloud
4. ✅ **Iterate**: Add features based on feedback

---

**Questions?** See [dashboard/README.md](../../dashboard/README.md) or Streamlit docs at [docs.streamlit.io](https://docs.streamlit.io)

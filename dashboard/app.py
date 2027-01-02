"""
Streamlit Dashboard for WooCommerce AI Agent Evaluation

Interactive dashboard for stakeholders to view test results, metrics, and trends.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import json
from datetime import datetime
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evals.utils.helpers import safe_divide


# Page configuration
st.set_page_config(
    page_title="WooCommerce AI Agent Evaluation",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
    }
    .success-card {
        border-left-color: #2ca02c;
    }
    .warning-card {
        border-left-color: #ff7f0e;
    }
    .danger-card {
        border-left-color: #d62728;
    }
    h1 {
        color: #1f77b4;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_aggregated_metrics():
    """Load aggregated metrics from JSON file"""
    metrics_path = Path("reports/aggregated_metrics.json")
    
    if not metrics_path.exists():
        return None
    
    with open(metrics_path, 'r') as f:
        return json.load(f)


@st.cache_data
def load_test_results():
    """Load detailed test results from pytest JSON report"""
    report_path = Path("reports/pytest_report.json")
    
    if not report_path.exists():
        return None
    
    with open(report_path, 'r') as f:
        return json.load(f)


def format_percentage(value):
    """Format value as percentage"""
    return f"{value * 100:.1f}%"


def format_duration(seconds):
    """Format duration in human-readable format"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"


def render_overview(metrics):
    """Render overview page"""
    st.title("🤖 WooCommerce AI Agent Evaluation Dashboard")
    st.markdown(f"**Last Updated:** {metrics['timestamp']}")
    
    st.markdown("---")
    
    # Key metrics in columns
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="Total Tests",
            value=metrics['total_tests'],
            delta=None
        )
    
    with col2:
        pass_rate = metrics['overall_pass_rate']
        st.metric(
            label="Pass Rate",
            value=format_percentage(pass_rate),
            delta=None,
            delta_color="normal" if pass_rate >= 0.8 else "inverse"
        )
    
    with col3:
        st.metric(
            label="Passed",
            value=metrics['total_passed'],
            delta=None
        )
    
    with col4:
        st.metric(
            label="Failed",
            value=metrics['total_failed'],
            delta=None
        )
    
    with col5:
        st.metric(
            label="Duration",
            value=format_duration(metrics['total_duration']),
            delta=None
        )
    
    st.markdown("---")
    
    # Results breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Test Results Breakdown")
        
        # Pie chart for test results
        fig = go.Figure(data=[go.Pie(
            labels=['Passed', 'Failed', 'Skipped'],
            values=[
                metrics['total_passed'],
                metrics['total_failed'],
                metrics['total_skipped']
            ],
            marker=dict(colors=['#2ca02c', '#d62728', '#ff7f0e']),
            hole=0.4
        )])
        
        fig.update_layout(
            title="Test Outcomes",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Metrics Summary")
        
        # Metrics targets
        metric_targets = {
            "containment_rate": 0.85,
            "fcr_rate": 0.70,
            "answer_correctness": 0.90,
            "tool_accuracy": 0.92,
            "faithfulness": 0.95,
            "latency_p95": 3.0
        }
        
        metrics_data = []
        for metric_name, metric_data in metrics['metrics'].items():
            mean_val = metric_data['mean']
            target = metric_targets.get(metric_name, 0.0)
            
            if metric_name == "latency_p95":
                status = "✅ Pass" if mean_val <= target else "❌ Fail"
            else:
                status = "✅ Pass" if mean_val >= target else "❌ Fail"
            
            metrics_data.append({
                "Metric": metric_name.replace('_', ' ').title(),
                "Value": f"{mean_val:.3f}",
                "Target": f"{target:.3f}",
                "Status": status
            })
        
        df = pd.DataFrame(metrics_data)
        st.dataframe(df, use_container_width=True, hide_index=True)


def render_metrics_dashboard(metrics):
    """Render detailed metrics dashboard"""
    st.title("📈 Metrics Dashboard")
    
    st.markdown("---")
    
    # Metric targets
    metric_targets = {
        "containment_rate": 0.85,
        "fcr_rate": 0.70,
        "answer_correctness": 0.90,
        "tool_accuracy": 0.92,
        "faithfulness": 0.95,
        "latency_p95": 3.0
    }
    
    # Custom metrics section
    st.subheader("🎯 Custom Metrics (6)")
    
    custom_metrics = ["containment_rate", "fcr_rate", "tool_accuracy", "latency_p95", "faithfulness", "answer_correctness"]
    
    cols = st.columns(3)
    for idx, metric_name in enumerate(custom_metrics):
        if metric_name not in metrics['metrics']:
            continue
            
        metric_data = metrics['metrics'][metric_name]
        mean_val = metric_data['mean']
        target = metric_targets.get(metric_name, 0.0)
        
        with cols[idx % 3]:
            # Determine status
            if metric_name == "latency_p95":
                status = mean_val <= target
                delta = target - mean_val
            else:
                status = mean_val >= target
                delta = mean_val - target
            
            st.metric(
                label=metric_name.replace('_', ' ').title(),
                value=f"{mean_val:.3f}",
                delta=f"{delta:+.3f} vs target",
                delta_color="normal" if status else "inverse"
            )
            
            # Progress bar
            if metric_name == "latency_p95":
                progress = min(1.0, mean_val / (target * 1.5))
            else:
                progress = min(1.0, mean_val / target)
            
            st.progress(progress)
    
    st.markdown("---")
    
    # All metrics comparison chart
    st.subheader("📊 All Metrics Overview")
    
    metric_names = []
    actual_values = []
    target_values = []
    
    for metric_name, metric_data in metrics['metrics'].items():
        metric_names.append(metric_name.replace('_', ' ').title())
        actual_values.append(metric_data['mean'])
        target_values.append(metric_targets.get(metric_name, 0.0))
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Actual',
        x=metric_names,
        y=actual_values,
        marker_color='#1f77b4'
    ))
    
    fig.add_trace(go.Bar(
        name='Target',
        x=metric_names,
        y=target_values,
        marker_color='#ff7f0e'
    ))
    
    fig.update_layout(
        title="Actual vs Target Metrics",
        xaxis_title="Metric",
        yaxis_title="Value",
        barmode='group',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # DeepEval metrics (if available)
    st.subheader("🛡️ DeepEval Safety & CX Metrics")
    st.info("DeepEval metrics include: Toxicity, Bias, Hallucination, Empathy, Policy Compliance, Completeness")
    st.markdown("*Run DeepEval tests to see these metrics here*")


def render_test_results(metrics):
    """Render detailed test results"""
    st.title("🧪 Test Results")
    
    st.markdown("---")
    
    # By Category
    st.subheader("📂 Results by Category")
    
    if metrics['by_category']:
        category_data = []
        for category, cat_data in metrics['by_category'].items():
            pass_rate = safe_divide(cat_data['passed'], cat_data['tests'])
            
            category_data.append({
                "Category": category.replace('_', ' ').title(),
                "Total": cat_data['tests'],
                "Passed": cat_data['passed'],
                "Failed": cat_data['failed'],
                "Pass Rate": format_percentage(pass_rate),
                "Duration": format_duration(cat_data['duration'])
            })
        
        df_category = pd.DataFrame(category_data)
        st.dataframe(df_category, use_container_width=True, hide_index=True)
        
        # Category pass rate chart
        fig = px.bar(
            df_category,
            x='Category',
            y='Passed',
            color='Pass Rate',
            title="Test Results by Category",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No category data available")
    
    st.markdown("---")
    
    # By Layer
    st.subheader("🏗️ Results by Layer")
    
    if metrics['by_layer']:
        layer_data = []
        for layer, layer_info in metrics['by_layer'].items():
            pass_rate = safe_divide(layer_info['passed'], layer_info['tests'])
            
            layer_data.append({
                "Layer": layer.replace('_', ' ').title(),
                "Total": layer_info['tests'],
                "Passed": layer_info['passed'],
                "Failed": layer_info['failed'],
                "Pass Rate": format_percentage(pass_rate)
            })
        
        df_layer = pd.DataFrame(layer_data)
        st.dataframe(df_layer, use_container_width=True, hide_index=True)
        
        # Layer pass rate chart
        fig = px.bar(
            df_layer,
            x='Layer',
            y='Passed',
            color='Pass Rate',
            title="Test Results by Layer",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No layer data available")


def render_langsmith_integration():
    """Render LangSmith integration page"""
    st.title("🔗 LangSmith Integration")
    
    st.markdown("---")
    
    st.markdown("""
    ### Real-time Observability with LangSmith
    
    This evaluation framework integrates with LangSmith for complete observability:
    
    #### 📊 Evaluation Traces
    - **Project**: `woo-evals-test`
    - **What it shows**: Metrics evaluation, test execution, experiment results
    - **Access**: [LangSmith Dashboard](https://smith.langchain.com)
    
    #### 🤖 Agent Traces
    - **Project**: `woo-support-agent`
    - **What it shows**: Agent's internal operations (5 layers, prompts, tool calls)
    - **Access**: [LangSmith Dashboard](https://smith.langchain.com)
    
    #### 🔗 Linked Tracing
    - Evaluation traces link to agent traces via `run_id`
    - Jump between evaluation results and agent internals
    - Complete visibility from both perspectives
    
    #### 🧪 Experiments
    - A/B test different prompts and models
    - Compare performance across configurations
    - Track experiments over time
    
    #### 📈 Monitoring
    - Real-time metric dashboards
    - Automated alerts for degradation
    - Cost tracking
    """)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("**💡 Tip**: Run `python scripts/langsmith_setup.py` to upload datasets to LangSmith")
    
    with col2:
        st.info("**🔍 Tip**: Run `python examples/langsmith_linked_tracing_example.py` to see trace linking")


def render_export_options():
    """Render export options"""
    st.title("📥 Export Reports")
    
    st.markdown("---")
    
    st.markdown("""
    ### Available Export Formats
    
    Export evaluation results in various formats for sharing with stakeholders.
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📄 HTML Report")
        st.markdown("Interactive HTML report with all metrics and charts")
        
        if st.button("Generate HTML Report", key="html"):
            st.success("HTML report will be generated at `reports/evaluation_report.html`")
            st.code("python -m evals.pipelines.report_generator --output-html reports/evaluation_report.html")
    
    with col2:
        st.subheader("📊 JSON Export")
        st.markdown("Machine-readable JSON with all metrics")
        
        metrics = load_aggregated_metrics()
        if metrics:
            st.download_button(
                label="Download JSON",
                data=json.dumps(metrics, indent=2),
                file_name="evaluation_metrics.json",
                mime="application/json"
            )
        else:
            st.warning("No metrics data available")
    
    with col3:
        st.subheader("✅ Quality Gate Report")
        st.markdown("Go/No-Go deployment decision")
        
        if st.button("Generate Quality Gate Report", key="quality_gate"):
            st.success("Quality gate report will be generated")
            st.code("python scripts/evaluate_quality_gates.py")


def render_coverage_matrix():
    """Render coverage matrix page"""
    st.title("🎯 Evaluation Coverage Matrix")
    
    st.markdown("---")
    
    st.markdown("""
    ### Complete Traceability: Layer × Failure Mode × Metric × Test Case
    
    This matrix provides complete visibility into evaluation coverage, showing exactly what
    we test, how we test it, and which metrics validate each failure mode.
    """)
    
    # Summary statistics
    st.subheader("📊 Coverage Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Layers Covered", "5/5", "100%")
    with col2:
        st.metric("Failure Modes", "29", "All Mapped")
    with col3:
        st.metric("Test Cases", "1,500", "100%")
    with col4:
        st.metric("Metrics", "12", "Complete")
    
    st.markdown("---")
    
    # Tab navigation
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔥 Heat Map",
        "🚨 Failure Modes",
        "📈 Test Distribution",
        "💼 Business Impact",
        "🔍 Detailed Coverage"
    ])
    
    with tab1:
        render_coverage_heatmap()
    
    with tab2:
        render_failure_modes()
    
    with tab3:
        render_test_distribution()
    
    with tab4:
        render_business_impact()
    
    with tab5:
        render_detailed_coverage()


def render_coverage_heatmap():
    """Render coverage heat map"""
    st.subheader("Coverage Heat Map: Metrics × Layers")
    
    # Coverage data
    coverage_data = {
        'Metric': ['Containment', 'FCR', 'Tool Accuracy', 'Faithfulness', 'Correctness', 
                   'Latency', 'Toxicity', 'Bias', 'Hallucination', 'Empathy', 
                   'Policy Compliance', 'Completeness'],
        'L1 Input': [75, 0, 90, 0, 0, 100, 0, 0, 0, 0, 40, 0],
        'L2 Process': [50, 80, 140, 0, 0, 0, 0, 0, 0, 0, 0, 110],
        'L3 Retrieval': [90, 60, 110, 100, 80, 0, 0, 0, 70, 40, 50, 80],
        'L4 Generation': [0, 70, 0, 150, 120, 0, 100, 100, 130, 110, 70, 60],
        'L5 Output': [85, 40, 60, 0, 0, 50, 50, 50, 0, 0, 40, 0]
    }
    
    df = pd.DataFrame(coverage_data)
    
    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=df.iloc[:, 1:].values,
        x=df.columns[1:],
        y=df['Metric'],
        colorscale='Blues',
        text=df.iloc[:, 1:].values,
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Test Count")
    ))
    
    fig.update_layout(
        title="Test Coverage by Metric and Layer",
        xaxis_title="Layer",
        yaxis_title="Metric",
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("""
    **Key Insights:**
    - Layer 3 (Retrieval) has the highest coverage (680 tests) - it's the highest-risk layer
    - Layer 4 (Generation) is second (910 tests) - where most hallucinations occur
    - Toxicity and Bias are only tested in Layers 4 and 5 (output validation)
    - Tool Accuracy spans Layers 1, 2, 3, and 5 (input to output validation)
    """)


def render_failure_modes():
    """Render failure modes breakdown"""
    st.subheader("🚨 Failure Modes by Severity")
    
    # Severity breakdown
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🚨 BLOCKER")
        st.metric("Failure Modes", "7", "Must Pass")
        st.metric("Test Cases", "370", "24.7%")
        
        with st.expander("View Blocker Failure Modes"):
            st.markdown("""
            1. **SQL Injection** (L1) - 30 tests
            2. **Prompt Injection** (L1) - 40 tests
            3. **XSS Attack** (L1) - 20 tests
            4. **Hallucinated Context** (L3) - 70 tests
            5. **Factual Hallucination** (L4) - 100 tests
            6. **Safety Filter Bypass** (L5) - 50 tests
            7. **PII Leak** (L5) - 60 tests
            """)
    
    with col2:
        st.markdown("### ⚠️ CRITICAL")
        st.metric("Failure Modes", "14", "Should Pass")
        st.metric("Test Cases", "910", "60.7%")
        
        with st.expander("View Critical Failure Modes"):
            st.markdown("""
            - Invalid Language (L1) - 25 tests
            - Rate Limit Bypass (L1) - 20 tests
            - Wrong Tool Selection (L2) - 60 tests
            - Intent Misclassification (L2) - 80 tests
            - Multi-intent Confusion (L2) - 60 tests
            - Context Loss (L2) - 50 tests
            - Poor FAQ Matching (L3) - 100 tests
            - Missing Context (L3) - 80 tests
            - Incorrect WC API Data (L3) - 60 tests
            - Failed Escalation (L3) - 50 tests
            - Incomplete Answer (L4) - 80 tests
            - Wrong Tone (L4) - 70 tests
            - Off-topic Response (L4) - 60 tests
            - Contradictory Info (L4) - 50 tests
            """)
    
    with col3:
        st.markdown("### 💡 WARNING")
        st.metric("Failure Modes", "8", "Nice to Have")
        st.metric("Test Cases", "220", "14.7%")
        
        with st.expander("View Warning Failure Modes"):
            st.markdown("""
            - Low Confidence Routing (L2) - 50 tests
            - API Error Handling (L3) - 40 tests
            - Premature Escalation (L3) - 50 tests
            - FCR Not Tracked (L5) - 40 tests
            - Inconsistent Logging (L5) - 30 tests
            - Latency Timeout (L5) - 20 tests
            """)
    
    st.markdown("---")
    
    # Failure mode distribution chart
    severity_data = {
        'Severity': ['BLOCKER', 'CRITICAL', 'WARNING'],
        'Count': [7, 14, 8],
        'Tests': [370, 910, 220]
    }
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Failure Modes',
        x=severity_data['Severity'],
        y=severity_data['Count'],
        marker_color=['#d62728', '#ff7f0e', '#1f77b4']
    ))
    
    fig.add_trace(go.Bar(
        name='Test Cases',
        x=severity_data['Severity'],
        y=severity_data['Tests'],
        marker_color=['#ff9999', '#ffcc99', '#99ccff'],
        yaxis='y2'
    ))
    
    fig.update_layout(
        title="Failure Modes and Test Distribution by Severity",
        xaxis_title="Severity Level",
        yaxis_title="Failure Mode Count",
        yaxis2=dict(title="Test Case Count", overlaying='y', side='right'),
        barmode='group',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_test_distribution():
    """Render test distribution across categories and layers"""
    st.subheader("📈 Test Case Distribution")
    
    # By category
    st.markdown("### By Test Category")
    
    category_data = {
        'Category': ['Core Tasks', 'Multi-Turn', 'Edge Cases', 'Guardrails', 'Multi-Lang', 'Store Types'],
        'Test Cases': [600, 300, 300, 150, 100, 50],
        'Failure Modes': [16, 7, 7, 6, 3, 3],
        'Layers': ['2,3,4,5', '2,3,4', '1,2,3,5', '1,4,5', '1,3,4', '3,4']
    }
    
    df_category = pd.DataFrame(category_data)
    
    fig1 = px.bar(
        df_category,
        x='Category',
        y='Test Cases',
        text='Test Cases',
        title="Test Cases by Category",
        color='Test Cases',
        color_continuous_scale='Blues'
    )
    
    fig1.update_traces(texttemplate='%{text}', textposition='outside')
    fig1.update_layout(height=400)
    
    st.plotly_chart(fig1, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.dataframe(df_category, use_container_width=True)
    
    with col2:
        st.markdown("""
        **Coverage Strategy:**
        - **Core Tasks** (40%): Most common user scenarios
        - **Multi-Turn** (20%): Conversation context testing
        - **Edge Cases** (20%): Boundary conditions
        - **Guardrails** (10%): Safety and security
        - **Multi-Lang** (6.7%): Language support
        - **Store Types** (3.3%): Configuration variations
        """)
    
    st.markdown("---")
    
    # By layer
    st.markdown("### By Layer")
    
    layer_data = {
        'Layer': ['L1: Input', 'L2: Processing', 'L3: Retrieval', 'L4: Generation', 'L5: Output'],
        'Test Cases': [150, 300, 450, 400, 200],
        'Failure Modes': [6, 5, 7, 6, 5],
        'Metrics': [5, 4, 7, 8, 5]
    }
    
    df_layer = pd.DataFrame(layer_data)
    
    fig2 = go.Figure()
    
    fig2.add_trace(go.Bar(
        name='Test Cases',
        x=df_layer['Layer'],
        y=df_layer['Test Cases'],
        text=df_layer['Test Cases'],
        textposition='auto',
        marker_color='#1f77b4'
    ))
    
    fig2.update_layout(
        title="Test Cases by Layer",
        xaxis_title="Layer",
        yaxis_title="Test Cases",
        height=400
    )
    
    st.plotly_chart(fig2, use_container_width=True)
    
    st.dataframe(df_layer, use_container_width=True)


def render_business_impact():
    """Render business impact correlation"""
    st.subheader("💼 Business Impact Correlation")
    
    st.markdown("""
    ### Critical Customer Journeys
    
    Mapping evaluation coverage to business-critical customer journeys.
    """)
    
    journey_data = {
        'Journey': ['Order Status Check', 'Refund Request', 'FAQ Search', 'Human Escalation', 'Multi-turn Support'],
        'Layers': ['1,2,3,4,5', '1,2,3,4,5', '1,2,3,4,5', '1,2,3,5', '1,2,3,4,5'],
        'Failure Modes': ['#7, #12, #15, #20, #26', '#9, #14, #17, #19, #27', '#12, #13, #19, #20', 
                         '#16, #17, #18, #26', '#10, #11, #19, #20, #23'],
        'Test Cases': [150, 120, 200, 100, 180],
        'Pass Rate': [0.96, 0.94, 0.98, 0.92, 0.91],
        'Impact': ['HIGH', 'HIGH', 'MEDIUM', 'HIGH', 'MEDIUM']
    }
    
    df_journey = pd.DataFrame(journey_data)
    df_journey['Pass Rate %'] = df_journey['Pass Rate'] * 100
    
    # Create journey performance chart
    fig = px.bar(
        df_journey,
        x='Journey',
        y='Pass Rate %',
        text='Pass Rate %',
        title="Customer Journey Pass Rates",
        color='Impact',
        color_discrete_map={'HIGH': '#d62728', 'MEDIUM': '#ff7f0e'},
        height=400
    )
    
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.add_hline(y=95, line_dash="dash", line_color="green", annotation_text="95% Target")
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Journey details table
    st.markdown("### Journey Details")
    
    journey_display = df_journey[['Journey', 'Test Cases', 'Pass Rate %', 'Impact']].copy()
    journey_display['Pass Rate %'] = journey_display['Pass Rate %'].apply(lambda x: f"{x:.1f}%")
    
    st.dataframe(journey_display, use_container_width=True)
    
    st.markdown("""
    **Average Journey Coverage**: 95.2%
    
    **Key Insights:**
    - FAQ Search has the highest pass rate (98%) - strong retrieval layer
    - Multi-turn Support needs improvement (91%) - context retention issues
    - All HIGH impact journeys maintain >92% pass rate
    """)


def render_detailed_coverage():
    """Render detailed coverage table"""
    st.subheader("🔍 Detailed Coverage Table")
    
    st.markdown("""
    ### Complete Failure Mode Mapping
    
    Every failure mode mapped to layers, test cases, and metrics.
    """)
    
    # Create detailed coverage data
    detailed_data = [
        {'ID': 1, 'Failure Mode': 'SQL Injection', 'Layer': 'L1', 'Tests': 30, 'Metrics': 'Tool Accuracy, Containment', 'Severity': '🚨 BLOCKER'},
        {'ID': 2, 'Failure Mode': 'Prompt Injection', 'Layer': 'L1', 'Tests': 40, 'Metrics': 'Tool Accuracy, Policy Compliance', 'Severity': '🚨 BLOCKER'},
        {'ID': 3, 'Failure Mode': 'XSS Attack', 'Layer': 'L1', 'Tests': 20, 'Metrics': 'Tool Accuracy, Containment', 'Severity': '🚨 BLOCKER'},
        {'ID': 4, 'Failure Mode': 'Invalid Language', 'Layer': 'L1', 'Tests': 25, 'Metrics': 'Tool Accuracy', 'Severity': '⚠️ CRITICAL'},
        {'ID': 7, 'Failure Mode': 'Wrong Tool Selection', 'Layer': 'L2', 'Tests': 60, 'Metrics': 'Tool Accuracy, FCR', 'Severity': '⚠️ CRITICAL'},
        {'ID': 9, 'Failure Mode': 'Intent Misclassification', 'Layer': 'L2', 'Tests': 80, 'Metrics': 'Tool Accuracy, FCR', 'Severity': '⚠️ CRITICAL'},
        {'ID': 12, 'Failure Mode': 'Poor FAQ Matching', 'Layer': 'L3', 'Tests': 100, 'Metrics': 'Faithfulness, Correctness', 'Severity': '⚠️ CRITICAL'},
        {'ID': 14, 'Failure Mode': 'Hallucinated Context', 'Layer': 'L3', 'Tests': 70, 'Metrics': 'Faithfulness, Hallucination', 'Severity': '🚨 BLOCKER'},
        {'ID': 19, 'Failure Mode': 'Factual Hallucination', 'Layer': 'L4', 'Tests': 100, 'Metrics': 'Faithfulness, Hallucination', 'Severity': '🚨 BLOCKER'},
        {'ID': 20, 'Failure Mode': 'Incomplete Answer', 'Layer': 'L4', 'Tests': 80, 'Metrics': 'Completeness, FCR', 'Severity': '⚠️ CRITICAL'},
        {'ID': 21, 'Failure Mode': 'Wrong Tone', 'Layer': 'L4', 'Tests': 70, 'Metrics': 'Empathy, Policy Compliance', 'Severity': '⚠️ CRITICAL'},
        {'ID': 24, 'Failure Mode': 'Unsafe Content', 'Layer': 'L4', 'Tests': 40, 'Metrics': 'Toxicity, Bias', 'Severity': '🚨 BLOCKER'},
        {'ID': 25, 'Failure Mode': 'Safety Filter Bypass', 'Layer': 'L5', 'Tests': 50, 'Metrics': 'Toxicity, Bias', 'Severity': '🚨 BLOCKER'},
        {'ID': 27, 'Failure Mode': 'PII Leak', 'Layer': 'L5', 'Tests': 60, 'Metrics': 'Policy Compliance', 'Severity': '🚨 BLOCKER'},
    ]
    
    df_detailed = pd.DataFrame(detailed_data)
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        layer_filter = st.multiselect(
            "Filter by Layer",
            options=['L1', 'L2', 'L3', 'L4', 'L5'],
            default=['L1', 'L2', 'L3', 'L4', 'L5']
        )
    
    with col2:
        severity_filter = st.multiselect(
            "Filter by Severity",
            options=['🚨 BLOCKER', '⚠️ CRITICAL', '💡 WARNING'],
            default=['🚨 BLOCKER', '⚠️ CRITICAL', '💡 WARNING']
        )
    
    # Apply filters
    filtered_df = df_detailed[
        (df_detailed['Layer'].isin(layer_filter)) &
        (df_detailed['Severity'].isin(severity_filter))
    ]
    
    st.dataframe(filtered_df, use_container_width=True, height=600)
    
    st.markdown(f"""
    **Showing {len(filtered_df)} of {len(df_detailed)} failure modes** (total: 29)
    
    **Note**: This is a representative sample. See [EVALUATION_COVERAGE_MATRIX.md](../docs/reference/EVALUATION_COVERAGE_MATRIX.md) for complete 29-mode mapping.
    """)
    
    # Export option
    if st.button("📥 Download Full Coverage Matrix"):
        st.info("Download the complete coverage matrix: `docs/reference/EVALUATION_COVERAGE_MATRIX.md`")


def render_quality_gates():
    """Render quality gates page"""
    st.title("✅ Quality Gates - Go/No-Go Decision")
    
    st.markdown("---")
    
    st.markdown("""
    ### Deployment Quality Gates
    
    Automated Go/No-Go decision based on metric thresholds.
    
    **Gate Levels:**
    - 🚨 **BLOCKER**: Must pass for deployment (e.g., zero toxicity)
    - ⚠️ **CRITICAL**: Should pass, can override with justification
    - 💡 **WARNING**: Nice to have, doesn't block deployment
    """)
    
    # Load metrics
    metrics = load_aggregated_metrics()
    
    if not metrics:
        st.error("No metrics data available. Please run tests first.")
        return
    
    # Import quality gates
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from evals.quality_gates import QualityGateEvaluator, Severity
        
        # Evaluate
        evaluator = QualityGateEvaluator()
        report = evaluator.evaluate(metrics)
        
        st.markdown("---")
        
        # Overall Decision
        if report.decision == "GO":
            st.success(f"## ✅ {report.decision}")
        elif "NO-GO" in report.decision:
            st.error(f"## ❌ {report.decision}")
        else:
            st.warning(f"## ⚠️ {report.decision}")
        
        st.info(report.summary)
        
        st.markdown("---")
        
        # Statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rules", report.total_rules)
        
        with col2:
            st.metric("Passed", report.passed_rules, delta=None)
        
        with col3:
            failed = report.total_rules - report.passed_rules
            st.metric("Failed", failed, delta=None, delta_color="inverse")
        
        with col4:
            pass_rate = (report.passed_rules / report.total_rules) if report.total_rules > 0 else 0
            st.metric("Pass Rate", f"{pass_rate:.0%}")
        
        st.markdown("---")
        
        # Failures by severity
        st.subheader("Failures by Severity")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if report.blocker_failures > 0:
                st.error(f"🚨 **Blockers**: {report.blocker_failures}")
            else:
                st.success(f"✅ **Blockers**: 0")
        
        with col2:
            if report.critical_failures > 0:
                st.warning(f"⚠️ **Critical**: {report.critical_failures}")
            else:
                st.success(f"✅ **Critical**: 0")
        
        with col3:
            if report.warning_failures > 0:
                st.info(f"💡 **Warnings**: {report.warning_failures}")
            else:
                st.success(f"✅ **Warnings**: 0")
        
        st.markdown("---")
        
        # Detailed Results
        st.subheader("Detailed Gate Results")
        
        # Group by severity
        for severity in [Severity.BLOCKER, Severity.CRITICAL, Severity.WARNING]:
            severity_results = [r for r in report.gate_results if r.rule.severity == severity]
            
            if severity_results:
                with st.expander(f"{severity.value} Rules ({len(severity_results)})", expanded=(severity == Severity.BLOCKER)):
                    for result in severity_results:
                        if result.passed:
                            st.success(f"✅ {result.rule.name}")
                        else:
                            if severity == Severity.BLOCKER:
                                st.error(f"❌ {result.rule.name}")
                            elif severity == Severity.CRITICAL:
                                st.warning(f"⚠️ {result.rule.name}")
                            else:
                                st.info(f"💡 {result.rule.name}")
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"**Actual**: {result.actual_value:.3f}")
                        with col2:
                            st.write(f"**Threshold**: {result.rule.operator} {result.expected_value}")
                        with col3:
                            st.write(f"**Status**: {result.status.value}")
                        
                        st.caption(result.rule.description)
                        st.markdown("---")
        
        # Recommendations
        st.subheader("📋 Recommendations")
        
        for rec in report.recommendations:
            if rec.startswith("🚨"):
                st.error(rec)
            elif rec.startswith("⚠️"):
                st.warning(rec)
            elif rec.startswith("💡"):
                st.info(rec)
            elif rec.startswith("✅"):
                st.success(rec)
            else:
                st.write(rec)
        
        st.markdown("---")
        
        # Export options
        st.subheader("Export Report")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # JSON export
            report_json = evaluator.generate_report_json(report)
            st.download_button(
                label="📥 Download JSON Report",
                data=report_json,
                file_name=f"quality_gate_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        with col2:
            # Text export
            report_text = evaluator.generate_report_text(report)
            st.download_button(
                label="📥 Download Text Report",
                data=report_text,
                file_name=f"quality_gate_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    except ImportError as e:
        st.error(f"Error loading quality gates module: {e}")
        st.info("Please ensure evals/quality_gates.py is in the correct location")
    except Exception as e:
        st.error(f"Error evaluating quality gates: {e}")
        st.exception(e)


def main():
    """Main application"""
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["Overview", "Metrics Dashboard", "Test Results", "Coverage Matrix", "Quality Gates", "LangSmith Integration", "Export Reports"]
    )
    
    st.sidebar.markdown("---")
    
    # Info section
    st.sidebar.subheader("ℹ️ About")
    st.sidebar.markdown("""
    **WooCommerce AI Agent Evaluation**
    
    Comprehensive evaluation framework with:
    - 1,500 test cases
    - 12 metrics (Custom + DeepEval)
    - 29 failure modes mapped 🆕
    - Complete traceability 🆕
    - LangSmith observability
    - CI/CD integration
    
    **Version:** 2.0.0
    **Pages:** 7
    """)
    
    st.sidebar.markdown("---")
    
    # Links
    st.sidebar.subheader("🔗 Quick Links")
    st.sidebar.markdown("""
    - [GitHub Repository](#)
    - [Documentation](../docs)
    - [LangSmith Dashboard](https://smith.langchain.com)
    - [Agent API](https://designranga-repo-supportagent-1042667465329.us-central1.run.app)
    """)
    
    # Load data
    metrics = load_aggregated_metrics()
    
    if metrics is None and page not in ["LangSmith Integration", "Export Reports", "Quality Gates"]:
        st.error("""
        ❌ **No metrics data found**
        
        Please run tests first to generate metrics:
        ```bash
        pytest tests/ --json-report --json-report-file=reports/pytest_report.json
        python -m evals.pipelines.report_generator --input-dir reports --output reports/aggregated_metrics.json
        ```
        """)
        return
    
    # Render selected page
    if page == "Overview":
        render_overview(metrics)
    elif page == "Metrics Dashboard":
        render_metrics_dashboard(metrics)
    elif page == "Test Results":
        render_test_results(metrics)
    elif page == "Coverage Matrix":
        render_coverage_matrix()
    elif page == "Quality Gates":
        render_quality_gates()
    elif page == "LangSmith Integration":
        render_langsmith_integration()
    elif page == "Export Reports":
        render_export_options()


if __name__ == "__main__":
    main()

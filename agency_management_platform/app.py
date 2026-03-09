"""
Agency Management Platform - Main Application
A comprehensive insurance agency management system inspired by Applied Epic.

This is a production-ready demo built with Streamlit for client presentation.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import app_config, feature_tracking
from data.sample_data import get_all_sample_data, generate_kpi_data, get_monthly_revenue

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title=app_config.name,
    page_icon=app_config.page_icon,
    layout=app_config.layout,
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #1E3A5F;
        --secondary-color: #4A90A4;
        --accent-color: #28A745;
        --warning-color: #FFC107;
        --danger-color: #DC3545;
        --bg-light: #F8F9FA;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 600;
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }
    
    /* KPI Card styling */
    .kpi-card {
        background: white;
        padding: 1.25rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        border-left: 4px solid var(--primary-color);
        height: 100%;
    }
    
    .kpi-card.success {
        border-left-color: var(--accent-color);
    }
    
    .kpi-card.warning {
        border-left-color: var(--warning-color);
    }
    
    .kpi-card.danger {
        border-left-color: var(--danger-color);
    }
    
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 700;
        color: #1E3A5F;
        margin: 0.5rem 0;
    }
    
    .kpi-label {
        font-size: 0.875rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .kpi-change {
        font-size: 0.875rem;
        display: flex;
        align-items: center;
        gap: 0.25rem;
    }
    
    .kpi-change.positive {
        color: var(--accent-color);
    }
    
    .kpi-change.negative {
        color: var(--danger-color);
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1E3A5F;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #E9ECEF;
    }
    
    /* Status badges */
    .status-badge {
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
        display: inline-block;
    }
    
    .status-active { background: #D4EDDA; color: #155724; }
    .status-pending { background: #FFF3CD; color: #856404; }
    .status-expired { background: #F8D7DA; color: #721C24; }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1E3A5F 0%, #2C4A6E 100%);
    }
    
    /* Progress bar */
    .progress-container {
        background: #E9ECEF;
        border-radius: 10px;
        height: 8px;
        overflow: hidden;
    }
    
    .progress-bar {
        height: 100%;
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    /* Feature tracking table */
    .feature-complete { color: #28A745; }
    .feature-progress { color: #FFC107; }
    .feature-planned { color: #6C757D; }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Data table styling */
    .dataframe {
        font-size: 0.875rem;
    }
    
    /* Quick actions */
    .quick-action {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #E9ECEF;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    
    .quick-action:hover {
        border-color: var(--primary-color);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


# ==================== DATA LOADING ====================
@st.cache_data(ttl=3600)
def load_data():
    """Load all sample data with caching."""
    return get_all_sample_data()


# ==================== HELPER FUNCTIONS ====================
def format_currency(value: float) -> str:
    """Format number as currency."""
    if value >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif value >= 1_000:
        return f"${value/1_000:.0f}K"
    return f"${value:,.2f}"


def format_number(value: int) -> str:
    """Format number with commas."""
    return f"{value:,}"


def render_kpi_card(label: str, value: str, change: float = None, card_type: str = "default"):
    """Render a KPI metric card."""
    change_html = ""
    if change is not None:
        change_class = "positive" if change >= 0 else "negative"
        arrow = "↑" if change >= 0 else "↓"
        change_html = f'<div class="kpi-change {change_class}">{arrow} {abs(change)}% vs last period</div>'
    
    st.markdown(f"""
        <div class="kpi-card {card_type}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {change_html}
        </div>
    """, unsafe_allow_html=True)


def render_progress_bar(value: float, max_value: float = 100, color: str = "#4A90A4"):
    """Render a progress bar."""
    percentage = min((value / max_value) * 100, 100)
    st.markdown(f"""
        <div class="progress-container">
            <div class="progress-bar" style="width: {percentage}%; background: {color};"></div>
        </div>
    """, unsafe_allow_html=True)


# ==================== MAIN DASHBOARD ====================
def main():
    """Main dashboard view."""
    
    # Load data
    data = load_data()
    kpis = data["kpis"]
    
    # Header
    st.markdown("""
        <div class="main-header">
            <h1>🏢 Agency Management Platform</h1>
            <p>Complete overview of your insurance agency operations</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Date filter row
    col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
    with col1:
        date_range = st.selectbox(
            "Period",
            ["Today", "This Week", "This Month", "This Quarter", "This Year", "Custom"],
            index=2
        )
    with col2:
        if date_range == "Custom":
            start_date = st.date_input("Start Date", datetime.now() - timedelta(days=30))
    with col3:
        if date_range == "Custom":
            end_date = st.date_input("End Date", datetime.now())
    
    st.markdown("---")
    
    # KPI Row 1 - Main Metrics
    st.markdown('<div class="section-header">📊 Key Performance Indicators</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        render_kpi_card("Total Premium", format_currency(kpis["total_premium"]), kpis["premium_change"], "success")
    
    with col2:
        render_kpi_card("Active Policies", format_number(kpis["active_policies"]), kpis["policies_change"])
    
    with col3:
        render_kpi_card("New Business", format_currency(kpis["new_business"]), kpis["new_business_change"], "success")
    
    with col4:
        render_kpi_card("Retention Rate", f"{kpis['retention_rate']}%", kpis["retention_change"], "success")
    
    with col5:
        render_kpi_card("Commission Earned", format_currency(kpis["commission_earned"]), kpis["commission_change"])
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # KPI Row 2 - Operational Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        render_kpi_card("Pending Renewals", str(kpis["pending_renewals"]), card_type="warning")
    
    with col2:
        render_kpi_card("Open Quotes", str(kpis["open_quotes"]))
    
    with col3:
        render_kpi_card("Claims MTD", str(kpis["claims_mtd"]))
    
    with col4:
        render_kpi_card("Total Customers", format_number(kpis["customer_count"]))
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts Row
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.markdown('<div class="section-header">📈 Revenue Trend</div>', unsafe_allow_html=True)
        
        revenue_df = data["monthly_revenue"]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=revenue_df["month"],
            y=revenue_df["total_revenue"],
            mode='lines+markers',
            name='Total Revenue',
            line=dict(color='#1E3A5F', width=3),
            marker=dict(size=8)
        ))
        
        fig.add_trace(go.Bar(
            x=revenue_df["month"],
            y=revenue_df["new_business"],
            name='New Business',
            marker_color='#4A90A4',
            opacity=0.7
        ))
        
        fig.add_trace(go.Bar(
            x=revenue_df["month"],
            y=revenue_df["renewals"],
            name='Renewals',
            marker_color='#28A745',
            opacity=0.7
        ))
        
        fig.update_layout(
            barmode='stack',
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=350,
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#E9ECEF', tickformat='$,.0f')
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<div class="section-header">📊 Policy Distribution</div>', unsafe_allow_html=True)
        
        policies_df = data["policies"]
        policy_dist = policies_df["line_of_business"].value_counts()
        
        fig = px.pie(
            values=policy_dist.values,
            names=policy_dist.index,
            color_discrete_sequence=['#1E3A5F', '#4A90A4', '#28A745', '#FFC107'],
            hole=0.4
        )
        
        fig.update_layout(
            height=350,
            margin=dict(l=20, r=20, t=30, b=20),
            legend=dict(orientation='h', yanchor='bottom', y=-0.1)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Sales Pipeline & Tasks
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="section-header">🎯 Sales Pipeline</div>', unsafe_allow_html=True)
        
        opportunities_df = data["opportunities"]
        pipeline = opportunities_df.groupby("stage").agg({
            "opportunity_id": "count",
            "expected_premium": "sum"
        }).reset_index()
        pipeline.columns = ["Stage", "Count", "Value"]
        
        # Order stages correctly
        stage_order = ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation", "Won", "Lost"]
        pipeline["Stage"] = pd.Categorical(pipeline["Stage"], categories=stage_order, ordered=True)
        pipeline = pipeline.sort_values("Stage")
        
        fig = px.funnel(
            pipeline[~pipeline["Stage"].isin(["Won", "Lost"])],
            x='Count',
            y='Stage',
            color_discrete_sequence=['#1E3A5F']
        )
        
        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor='white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<div class="section-header">✅ Recent Tasks</div>', unsafe_allow_html=True)
        
        tasks_df = data["tasks"]
        recent_tasks = tasks_df.nlargest(5, "created_date")[["title", "priority", "status", "assigned_to", "due_date"]]
        
        # Style the dataframe
        def style_priority(val):
            colors = {"High": "#DC3545", "Medium": "#FFC107", "Low": "#28A745"}
            return f'color: {colors.get(val, "#000000")}'
        
        def style_status(val):
            colors = {"Open": "#DC3545", "In Progress": "#FFC107", "Completed": "#28A745", "On Hold": "#6C757D"}
            return f'color: {colors.get(val, "#000000")}'
        
        st.dataframe(
            recent_tasks,
            use_container_width=True,
            hide_index=True,
            column_config={
                "title": st.column_config.TextColumn("Task", width="large"),
                "priority": st.column_config.TextColumn("Priority", width="small"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "assigned_to": st.column_config.TextColumn("Assigned To", width="medium"),
                "due_date": st.column_config.DateColumn("Due Date", width="small"),
            }
        )
    
    # Recent Activity & Quick Actions
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<div class="section-header">📋 Recent Policies</div>', unsafe_allow_html=True)
        
        policies_df = data["policies"]
        recent_policies = policies_df.nlargest(8, "last_modified")[
            ["policy_id", "customer_name", "policy_type", "carrier", "premium", "status", "expiration_date"]
        ]
        
        st.dataframe(
            recent_policies,
            use_container_width=True,
            hide_index=True,
            column_config={
                "policy_id": st.column_config.TextColumn("Policy ID", width="small"),
                "customer_name": st.column_config.TextColumn("Customer", width="medium"),
                "policy_type": st.column_config.TextColumn("Type", width="small"),
                "carrier": st.column_config.TextColumn("Carrier", width="small"),
                "premium": st.column_config.NumberColumn("Premium", format="$%.2f"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "expiration_date": st.column_config.DateColumn("Expires", width="small"),
            }
        )
    
    with col2:
        st.markdown('<div class="section-header">⚡ Quick Actions</div>', unsafe_allow_html=True)
        
        if st.button("➕ New Quote", use_container_width=True):
            st.switch_page("pages/5_📝_Quotes.py")
        
        if st.button("👤 Add Customer", use_container_width=True):
            st.switch_page("pages/4_👥_CRM.py")
        
        if st.button("📄 New Policy", use_container_width=True):
            st.switch_page("pages/2_📋_Policies.py")
        
        if st.button("📊 Run Report", use_container_width=True):
            st.switch_page("pages/10_📈_Reports.py")
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Feature Tracking Summary
        st.markdown('<div class="section-header">🚀 Feature Status</div>', unsafe_allow_html=True)
        
        status_counts = feature_tracking.get_status_counts()
        total = sum(status_counts.values())
        complete_pct = (status_counts["complete"] / total) * 100
        
        st.markdown(f"""
            <div style="text-align: center; padding: 1rem;">
                <div style="font-size: 2rem; font-weight: 700; color: #1E3A5F;">{status_counts['complete']}/{total}</div>
                <div style="font-size: 0.875rem; color: #6c757d;">Features Complete</div>
            </div>
        """, unsafe_allow_html=True)
        
        render_progress_bar(complete_pct, color="#28A745")
        
        st.markdown(f"""
            <div style="display: flex; justify-content: space-between; margin-top: 0.5rem; font-size: 0.75rem;">
                <span>✅ {status_counts['complete']} Complete</span>
                <span>🔄 {status_counts['in_progress']} In Progress</span>
                <span>📋 {status_counts['planned']} Planned</span>
            </div>
        """, unsafe_allow_html=True)


# ==================== SIDEBAR ====================
def render_sidebar():
    """Render the sidebar with navigation and info."""
    
    with st.sidebar:
        st.markdown("""
            <div style="text-align: center; padding: 1rem 0;">
                <h2 style="color: #1E3A5F; margin: 0;">🏢 AMP</h2>
                <p style="color: #6c757d; font-size: 0.75rem; margin: 0;">Agency Management Platform</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # User info
        st.markdown("""
            <div style="display: flex; align-items: center; gap: 0.75rem; padding: 0.5rem;">
                <div style="width: 40px; height: 40px; background: #1E3A5F; border-radius: 50%; 
                            display: flex; align-items: center; justify-content: center; color: white;">
                    👤
                </div>
                <div>
                    <div style="font-weight: 600; color: #1E3A5F;">Demo User</div>
                    <div style="font-size: 0.75rem; color: #6c757d;">Administrator</div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation
        st.markdown("**Navigation**")
        st.page_link("app.py", label="📊 Dashboard", icon="🏠")
        st.page_link("pages/2_📋_Policies.py", label="📋 Policies")
        st.page_link("pages/3_💼_Benefits.py", label="💼 Benefits")
        st.page_link("pages/4_👥_CRM.py", label="👥 CRM & Sales")
        st.page_link("pages/5_📝_Quotes.py", label="📝 Quotes")
        st.page_link("pages/6_💰_Accounting.py", label="💰 Accounting")
        st.page_link("pages/7_📁_Documents.py", label="📁 Documents")
        st.page_link("pages/8_⚙️_Workflows.py", label="⚙️ Workflows")
        st.page_link("pages/9_🔗_Insurers.py", label="🔗 Insurers")
        st.page_link("pages/10_📈_Reports.py", label="📈 Reports")
        st.page_link("pages/11_🚀_Feature_Tracking.py", label="🚀 Feature Tracking")
        
        st.markdown("---")
        
        # Version info
        st.markdown(f"""
            <div style="text-align: center; padding: 1rem 0; font-size: 0.75rem; color: #6c757d;">
                <div>Version {app_config.version}</div>
                <div>© 2026 Demo Build</div>
            </div>
        """, unsafe_allow_html=True)


# ==================== RUN APP ====================
if __name__ == "__main__":
    render_sidebar()
    main()

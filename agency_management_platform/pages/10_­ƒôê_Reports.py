"""
Reports & Analytics Page
Generate and export agency reports with data insights.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Reports | AMP", page_icon="📈", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">📈 Reports & Data Analytics</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Graphical business insights to boost productivity and focus on profitable relationships</p>
    </div>
""", unsafe_allow_html=True)

# Report selector
col1, col2, col3 = st.columns([2, 2, 1])

with col1:
    report_type = st.selectbox(
        "Select Report",
        ["Executive Dashboard", "Production Report", "Retention Analysis", "Commission Report",
         "Pipeline Report", "Policy Expiration Report", "Customer Analysis", "Carrier Performance"]
    )

with col2:
    date_range = st.selectbox(
        "Date Range",
        ["This Month", "Last Month", "This Quarter", "Last Quarter", "This Year", "Last Year", "Custom"]
    )

with col3:
    if st.button("📥 Export", use_container_width=True):
        st.download_button(
            "Download Report",
            "Report data would be exported here...",
            "report.csv",
            "text/csv"
        )

st.markdown("---")

# Render selected report
if report_type == "Executive Dashboard":
    # KPIs Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    kpis = data["kpis"]
    
    with col1:
        st.metric("Total Premium", f"${kpis['total_premium']:,.0f}", f"+{kpis['premium_change']}%")
    with col2:
        st.metric("Active Policies", f"{kpis['active_policies']:,}", f"+{kpis['policies_change']}%")
    with col3:
        st.metric("New Business", f"${kpis['new_business']:,.0f}", f"+{kpis['new_business_change']}%")
    with col4:
        st.metric("Retention Rate", f"{kpis['retention_rate']}%", f"+{kpis['retention_change']}%")
    with col5:
        st.metric("Commissions", f"${kpis['commission_earned']:,.0f}", f"+{kpis['commission_change']}%")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Revenue Trend")
        revenue_df = data["monthly_revenue"]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=revenue_df["month"], y=revenue_df["total_revenue"],
                                  mode='lines+markers', name='Total Revenue',
                                  line=dict(color='#1E3A5F', width=3)))
        fig.add_trace(go.Bar(x=revenue_df["month"], y=revenue_df["new_business"],
                             name='New Business', marker_color='#4A90A4', opacity=0.7))
        fig.add_trace(go.Bar(x=revenue_df["month"], y=revenue_df["renewals"],
                             name='Renewals', marker_color='#28A745', opacity=0.7))
        
        fig.update_layout(barmode='stack', height=400, legend=dict(orientation='h', y=1.1))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Policy Mix")
        policies_df = data["policies"]
        lob_mix = policies_df.groupby("line_of_business")["premium"].sum()
        
        fig = px.pie(values=lob_mix.values, names=lob_mix.index, hole=0.4,
                     color_discrete_sequence=['#1E3A5F', '#4A90A4'])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

elif report_type == "Production Report":
    st.subheader("📊 Production Report")
    
    policies_df = data["policies"]
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("New Policies", len(policies_df[policies_df["status"] == "Active"]))
    with col2:
        st.metric("Total Written Premium", f"${policies_df['premium'].sum():,.0f}")
    with col3:
        st.metric("Average Premium", f"${policies_df['premium'].mean():,.0f}")
    with col4:
        st.metric("Producers", policies_df["account_manager"].nunique())
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Production by Account Manager")
        am_prod = policies_df.groupby("account_manager")["premium"].sum().sort_values(ascending=True)
        fig = px.bar(x=am_prod.values, y=am_prod.index, orientation='h', color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=400, xaxis_title="Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Production by Carrier")
        carrier_prod = policies_df.groupby("carrier")["premium"].sum().sort_values(ascending=True).tail(10)
        fig = px.bar(x=carrier_prod.values, y=carrier_prod.index, orientation='h', color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=400, xaxis_title="Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Production Detail")
    st.dataframe(
        policies_df[["policy_id", "customer_name", "policy_type", "carrier", "premium", "effective_date", "account_manager"]]
        .sort_values("premium", ascending=False).head(20),
        use_container_width=True,
        hide_index=True
    )

elif report_type == "Commission Report":
    st.subheader("💵 Commission Report")
    
    commissions_df = data["commissions"]
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_earned = commissions_df[commissions_df["status"] == "Earned"]["commission_amount"].sum()
    total_paid = commissions_df[commissions_df["status"] == "Paid"]["commission_amount"].sum()
    total_pending = commissions_df[commissions_df["status"] == "Pending"]["commission_amount"].sum()
    avg_rate = commissions_df["commission_rate"].mean()
    
    with col1:
        st.metric("Total Earned", f"${total_earned:,.0f}")
    with col2:
        st.metric("Paid Out", f"${total_paid:,.0f}")
    with col3:
        st.metric("Pending", f"${total_pending:,.0f}")
    with col4:
        st.metric("Avg Rate", f"{avg_rate*100:.1f}%")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Commission by Carrier")
        carrier_comm = commissions_df.groupby("carrier")["commission_amount"].sum().sort_values(ascending=True)
        fig = px.bar(x=carrier_comm.values, y=carrier_comm.index, orientation='h', color_discrete_sequence=['#28A745'])
        fig.update_layout(height=400, xaxis_title="Commission", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Commission by Account Manager")
        am_comm = commissions_df.groupby("account_manager")["commission_amount"].sum().sort_values(ascending=True)
        fig = px.bar(x=am_comm.values, y=am_comm.index, orientation='h', color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=400, xaxis_title="Commission", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

elif report_type == "Pipeline Report":
    st.subheader("🎯 Sales Pipeline Report")
    
    opportunities_df = data["opportunities"]
    
    col1, col2, col3, col4 = st.columns(4)
    
    pipeline_value = opportunities_df[~opportunities_df["stage"].isin(["Won", "Lost"])]["expected_premium"].sum()
    won_value = opportunities_df[opportunities_df["stage"] == "Won"]["expected_premium"].sum()
    
    with col1:
        st.metric("Pipeline Value", f"${pipeline_value:,.0f}")
    with col2:
        st.metric("Won", f"${won_value:,.0f}")
    with col3:
        st.metric("Opportunities", len(opportunities_df))
    with col4:
        win_rate = len(opportunities_df[opportunities_df["stage"] == "Won"]) / len(opportunities_df) * 100
        st.metric("Win Rate", f"{win_rate:.0f}%")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pipeline Funnel")
        stage_data = opportunities_df.groupby("stage").agg({"opportunity_id": "count", "expected_premium": "sum"}).reset_index()
        stage_order = ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation", "Won", "Lost"]
        stage_data["stage"] = pd.Categorical(stage_data["stage"], categories=stage_order, ordered=True)
        stage_data = stage_data.sort_values("stage")
        
        fig = px.funnel(stage_data[~stage_data["stage"].isin(["Won", "Lost"])], 
                        x="opportunity_id", y="stage", color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Opportunities by Source")
        source_data = opportunities_df["source"].value_counts()
        fig = px.pie(values=source_data.values, names=source_data.index)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

elif report_type == "Policy Expiration Report":
    st.subheader("📅 Policy Expiration Report")
    
    policies_df = data["policies"]
    today = datetime.now()
    
    # Categorize by expiration timeframe
    policies_df["days_to_expiry"] = (pd.to_datetime(policies_df["expiration_date"]) - today).dt.days
    
    expiring_30 = policies_df[(policies_df["days_to_expiry"] >= 0) & (policies_df["days_to_expiry"] <= 30)]
    expiring_60 = policies_df[(policies_df["days_to_expiry"] > 30) & (policies_df["days_to_expiry"] <= 60)]
    expiring_90 = policies_df[(policies_df["days_to_expiry"] > 60) & (policies_df["days_to_expiry"] <= 90)]
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Expiring in 30 Days", len(expiring_30), f"${expiring_30['premium'].sum():,.0f}")
    with col2:
        st.metric("Expiring in 31-60 Days", len(expiring_60), f"${expiring_60['premium'].sum():,.0f}")
    with col3:
        st.metric("Expiring in 61-90 Days", len(expiring_90), f"${expiring_90['premium'].sum():,.0f}")
    with col4:
        total_expiring = len(expiring_30) + len(expiring_60) + len(expiring_90)
        st.metric("Total (90 Days)", total_expiring)
    
    st.markdown("---")
    
    st.subheader("Policies Expiring Soon")
    
    all_expiring = policies_df[(policies_df["days_to_expiry"] >= 0) & (policies_df["days_to_expiry"] <= 90)]
    
    st.dataframe(
        all_expiring[["policy_id", "customer_name", "policy_type", "carrier", "premium", 
                      "expiration_date", "days_to_expiry", "account_manager"]]
        .sort_values("days_to_expiry"),
        use_container_width=True,
        hide_index=True,
        column_config={
            "days_to_expiry": st.column_config.NumberColumn("Days to Expiry", format="%d days"),
            "premium": st.column_config.NumberColumn("Premium", format="$%.0f"),
        }
    )

else:
    st.info(f"📊 {report_type} - Report content would be displayed here")
    
    # Generic report template
    st.subheader("Report Parameters")
    col1, col2 = st.columns(2)
    with col1:
        st.multiselect("Filter by", ["Carrier", "Policy Type", "Account Manager", "Customer Type"])
    with col2:
        st.multiselect("Group by", ["Month", "Quarter", "Carrier", "Account Manager"])
    
    if st.button("Generate Report", use_container_width=True):
        st.success("Report generated!")
        st.dataframe(data["policies"].head(20), use_container_width=True, hide_index=True)

# Sidebar
with st.sidebar:
    st.markdown("### Report Library")
    
    st.markdown("**Standard Reports**")
    st.write("• Executive Dashboard")
    st.write("• Production Report")
    st.write("• Retention Analysis")
    st.write("• Commission Report")
    
    st.markdown("---")
    st.markdown("**Scheduled Reports**")
    st.write("• Weekly Summary - Mon 8AM")
    st.write("• Monthly Review - 1st")
    
    st.markdown("---")
    if st.button("📅 Schedule Report", use_container_width=True):
        st.info("Report scheduling coming soon!")

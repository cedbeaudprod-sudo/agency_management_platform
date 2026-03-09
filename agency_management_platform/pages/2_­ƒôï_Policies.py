"""
Policies Management Page
Handles all policy-related operations including viewing, creating, and managing policies.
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
from config.settings import app_config

st.set_page_config(page_title="Policies | AMP", page_icon="📋", layout="wide")

# Load data
@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
policies_df = data["policies"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">📋 Policy Management</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Real-time access to policy information at each stage of the lifecycle</p>
    </div>
""", unsafe_allow_html=True)

# Filters
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    status_filter = st.multiselect("Status", options=policies_df["status"].unique(), default=["Active"])
with col2:
    lob_filter = st.multiselect("Line of Business", options=policies_df["line_of_business"].unique())
with col3:
    carrier_filter = st.multiselect("Carrier", options=policies_df["carrier"].unique())
with col4:
    type_filter = st.multiselect("Policy Type", options=policies_df["policy_type"].unique())
with col5:
    search = st.text_input("🔍 Search", placeholder="Customer or Policy ID")

# Apply filters
filtered_df = policies_df.copy()
if status_filter:
    filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]
if lob_filter:
    filtered_df = filtered_df[filtered_df["line_of_business"].isin(lob_filter)]
if carrier_filter:
    filtered_df = filtered_df[filtered_df["carrier"].isin(carrier_filter)]
if type_filter:
    filtered_df = filtered_df[filtered_df["policy_type"].isin(type_filter)]
if search:
    filtered_df = filtered_df[
        filtered_df["customer_name"].str.contains(search, case=False) |
        filtered_df["policy_id"].str.contains(search, case=False)
    ]

st.markdown("---")

# KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Policies", f"{len(filtered_df):,}", f"{len(filtered_df[filtered_df['status']=='Active']):,} active")
with col2:
    total_premium = filtered_df["premium"].sum()
    st.metric("Total Premium", f"${total_premium:,.0f}")
with col3:
    avg_premium = filtered_df["premium"].mean()
    st.metric("Avg Premium", f"${avg_premium:,.0f}")
with col4:
    renewals = len(filtered_df[filtered_df["expiration_date"] <= datetime.now() + timedelta(days=30)])
    st.metric("Pending Renewals (30d)", renewals)

st.markdown("---")

# Main content
tab1, tab2, tab3 = st.tabs(["📋 Policy List", "📊 Analytics", "➕ New Policy"])

with tab1:
    # Action buttons
    col1, col2, col3, col4 = st.columns([1, 1, 1, 7])
    with col1:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
            st.rerun()
    with col2:
        if st.button("📥 Export"):
            st.download_button(
                "Download CSV",
                filtered_df.to_csv(index=False),
                "policies.csv",
                "text/csv"
            )
    with col3:
        if st.button("➕ New Policy"):
            st.session_state["show_new_policy"] = True
    
    # Display policies
    display_df = filtered_df[[
        "policy_id", "customer_name", "policy_type", "line_of_business", 
        "carrier", "premium", "status", "effective_date", "expiration_date"
    ]].sort_values("effective_date", ascending=False)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "policy_id": st.column_config.TextColumn("Policy ID", width="small"),
            "customer_name": st.column_config.TextColumn("Customer", width="medium"),
            "policy_type": st.column_config.TextColumn("Type", width="small"),
            "line_of_business": st.column_config.TextColumn("LOB", width="small"),
            "carrier": st.column_config.TextColumn("Carrier", width="small"),
            "premium": st.column_config.NumberColumn("Premium", format="$%.2f"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "effective_date": st.column_config.DateColumn("Effective", width="small"),
            "expiration_date": st.column_config.DateColumn("Expiration", width="small"),
        }
    )

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Premium by Carrier")
        carrier_premium = filtered_df.groupby("carrier")["premium"].sum().sort_values(ascending=True)
        fig = px.bar(
            x=carrier_premium.values,
            y=carrier_premium.index,
            orientation='h',
            color_discrete_sequence=['#1E3A5F']
        )
        fig.update_layout(height=400, showlegend=False, xaxis_title="Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Policy Status Distribution")
        status_dist = filtered_df["status"].value_counts()
        fig = px.pie(
            values=status_dist.values,
            names=status_dist.index,
            color_discrete_sequence=['#28A745', '#FFC107', '#DC3545', '#6C757D', '#17A2B8']
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Policies by Type")
        type_count = filtered_df["policy_type"].value_counts().head(10)
        fig = px.bar(x=type_count.index, y=type_count.values, color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=350, xaxis_title="", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Expiration Timeline")
        filtered_df["exp_month"] = pd.to_datetime(filtered_df["expiration_date"]).dt.to_period('M').astype(str)
        exp_timeline = filtered_df.groupby("exp_month").size()
        fig = px.line(x=exp_timeline.index, y=exp_timeline.values, markers=True)
        fig.update_layout(height=350, xaxis_title="Month", yaxis_title="Policies Expiring")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Create New Policy")
    
    with st.form("new_policy_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            customer = st.selectbox("Customer", options=data["customers"]["name"].tolist())
            policy_type = st.selectbox("Policy Type", options=["Auto", "Homeowners", "General Liability", "Workers Comp", "Commercial Auto", "Property"])
            carrier = st.selectbox("Carrier", options=data["carriers"]["carrier"].tolist())
            premium = st.number_input("Annual Premium", min_value=0.0, step=100.0)
        
        with col2:
            lob = st.selectbox("Line of Business", options=["Personal", "Commercial"])
            effective_date = st.date_input("Effective Date", datetime.now())
            expiration_date = st.date_input("Expiration Date", datetime.now() + timedelta(days=365))
            commission_rate = st.slider("Commission Rate", 0.0, 0.25, 0.10, 0.01)
        
        submitted = st.form_submit_button("Create Policy", use_container_width=True)
        
        if submitted:
            st.success(f"✅ Policy created successfully for {customer}!")
            st.balloons()

# Sidebar
with st.sidebar:
    st.markdown("### Quick Stats")
    st.metric("Total in View", len(filtered_df))
    st.metric("Active", len(filtered_df[filtered_df["status"] == "Active"]))
    st.metric("Premium Value", f"${filtered_df['premium'].sum():,.0f}")
    
    st.markdown("---")
    st.markdown("### Filters Applied")
    if status_filter:
        st.write(f"Status: {', '.join(status_filter)}")
    if lob_filter:
        st.write(f"LOB: {', '.join(lob_filter)}")
    if carrier_filter:
        st.write(f"Carrier: {', '.join(carrier_filter)}")

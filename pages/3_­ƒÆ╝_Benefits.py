"""
Benefits Management Page
Handles employee benefits plans, eligibility, and enrollment tracking.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Benefits | AMP", page_icon="💼", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
benefits_df = data["benefits"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">💼 Benefits Management</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Manage employee benefit plans, rates, coverages, and eligibility criteria</p>
    </div>
""", unsafe_allow_html=True)

# Filters
col1, col2, col3, col4 = st.columns(4)

with col1:
    type_filter = st.multiselect("Benefit Type", options=benefits_df["benefit_type"].unique())
with col2:
    carrier_filter = st.multiselect("Carrier", options=benefits_df["carrier"].unique())
with col3:
    status_filter = st.multiselect("Status", options=benefits_df["status"].unique(), default=["Active"])
with col4:
    search = st.text_input("🔍 Search Plans")

# Apply filters
filtered_df = benefits_df.copy()
if type_filter:
    filtered_df = filtered_df[filtered_df["benefit_type"].isin(type_filter)]
if carrier_filter:
    filtered_df = filtered_df[filtered_df["carrier"].isin(carrier_filter)]
if status_filter:
    filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]
if search:
    filtered_df = filtered_df[filtered_df["plan_name"].str.contains(search, case=False)]

st.markdown("---")

# KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Plans", len(filtered_df))
with col2:
    total_enrolled = filtered_df["enrolled_count"].sum()
    st.metric("Total Enrolled", f"{total_enrolled:,}")
with col3:
    avg_premium = filtered_df["monthly_premium"].mean()
    st.metric("Avg Monthly Premium", f"${avg_premium:,.0f}")
with col4:
    pending_renewals = len(filtered_df[filtered_df["status"] == "Pending Renewal"])
    st.metric("Pending Renewals", pending_renewals)

st.markdown("---")

# Main content
tab1, tab2, tab3 = st.tabs(["📋 Plan List", "📊 Analytics", "➕ New Plan"])

with tab1:
    st.dataframe(
        filtered_df[[
            "plan_id", "plan_name", "benefit_type", "carrier", 
            "monthly_premium", "deductible", "enrolled_count", "status"
        ]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "plan_id": st.column_config.TextColumn("Plan ID", width="small"),
            "plan_name": st.column_config.TextColumn("Plan Name", width="large"),
            "benefit_type": st.column_config.TextColumn("Type", width="small"),
            "carrier": st.column_config.TextColumn("Carrier", width="medium"),
            "monthly_premium": st.column_config.NumberColumn("Monthly Premium", format="$%.2f"),
            "deductible": st.column_config.NumberColumn("Deductible", format="$%.0f"),
            "enrolled_count": st.column_config.NumberColumn("Enrolled", format="%d"),
            "status": st.column_config.TextColumn("Status", width="small"),
        }
    )

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Enrollment by Benefit Type")
        type_enrollment = filtered_df.groupby("benefit_type")["enrolled_count"].sum().sort_values(ascending=True)
        fig = px.bar(x=type_enrollment.values, y=type_enrollment.index, orientation='h', color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=350, xaxis_title="Enrolled", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Premium Distribution")
        fig = px.histogram(filtered_df, x="monthly_premium", nbins=15, color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=350, xaxis_title="Monthly Premium", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Plans by Carrier")
        carrier_count = filtered_df["carrier"].value_counts()
        fig = px.pie(values=carrier_count.values, names=carrier_count.index)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Contribution Split")
        avg_employer = filtered_df["employer_contribution"].mean()
        avg_employee = filtered_df["employee_contribution"].mean()
        fig = px.pie(values=[avg_employer, avg_employee], names=["Employer", "Employee"],
                     color_discrete_sequence=['#28A745', '#4A90A4'])
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Create New Benefit Plan")
    
    with st.form("new_benefit_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            plan_name = st.text_input("Plan Name")
            benefit_type = st.selectbox("Benefit Type", ["Medical", "Dental", "Vision", "Life", "Disability", "401k"])
            carrier = st.selectbox("Carrier", ["BlueCross", "Aetna", "Cigna", "United Healthcare", "Humana"])
            monthly_premium = st.number_input("Monthly Premium", min_value=0.0, step=50.0)
        
        with col2:
            deductible = st.selectbox("Deductible", [500, 1000, 1500, 2000, 2500, 3000])
            employer_contrib = st.slider("Employer Contribution %", 0, 100, 80)
            coverage_level = st.selectbox("Coverage Level", ["Individual", "Individual + Spouse", "Family"])
            effective_date = st.date_input("Effective Date")
        
        submitted = st.form_submit_button("Create Plan", use_container_width=True)
        if submitted:
            st.success(f"✅ Plan '{plan_name}' created successfully!")

# Sidebar
with st.sidebar:
    st.markdown("### Benefits Summary")
    st.metric("Active Plans", len(filtered_df[filtered_df["status"] == "Active"]))
    st.metric("Total Enrolled", f"{filtered_df['enrolled_count'].sum():,}")
    
    st.markdown("---")
    st.markdown("### Plan Types")
    for btype in filtered_df["benefit_type"].unique():
        count = len(filtered_df[filtered_df["benefit_type"] == btype])
        st.write(f"• {btype}: {count}")

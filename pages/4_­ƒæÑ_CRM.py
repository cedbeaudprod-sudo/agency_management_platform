"""
CRM & Sales Automation Page
Manage prospects, opportunities, pipeline, and customer relationships.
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

st.set_page_config(page_title="CRM | AMP", page_icon="👥", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
opportunities_df = data["opportunities"]
customers_df = data["customers"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">👥 CRM & Sales Automation</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">View, monitor, track and forecast new business opportunities and renewals</p>
    </div>
""", unsafe_allow_html=True)

# KPIs
col1, col2, col3, col4, col5 = st.columns(5)

pipeline_value = opportunities_df[~opportunities_df["stage"].isin(["Won", "Lost"])]["expected_premium"].sum()
won_value = opportunities_df[opportunities_df["stage"] == "Won"]["expected_premium"].sum()
won_count = len(opportunities_df[opportunities_df["stage"] == "Won"])
lost_count = len(opportunities_df[opportunities_df["stage"] == "Lost"])

with col1:
    st.metric("Pipeline Value", f"${pipeline_value:,.0f}")
with col2:
    st.metric("Won This Period", f"${won_value:,.0f}")
with col3:
    st.metric("Total Opportunities", len(opportunities_df))
with col4:
    win_rate = (won_count / (won_count + lost_count) * 100) if (won_count + lost_count) > 0 else 0
    st.metric("Win Rate", f"{win_rate:.1f}%")
with col5:
    st.metric("Total Customers", len(customers_df))

st.markdown("---")

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["🎯 Pipeline", "👥 Customers", "📊 Analytics", "➕ New Opportunity"])

with tab1:
    st.subheader("Sales Pipeline")
    
    # Kanban-style view
    stages = ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation"]
    cols = st.columns(len(stages))
    
    for i, stage in enumerate(stages):
        with cols[i]:
            stage_opps = opportunities_df[opportunities_df["stage"] == stage]
            stage_value = stage_opps["expected_premium"].sum()
            
            st.markdown(f"""
                <div style="background: #F8F9FA; padding: 0.75rem; border-radius: 8px; margin-bottom: 0.5rem;">
                    <div style="font-weight: 600; color: #1E3A5F;">{stage}</div>
                    <div style="font-size: 0.875rem; color: #6c757d;">{len(stage_opps)} deals • ${stage_value:,.0f}</div>
                </div>
            """, unsafe_allow_html=True)
            
            for _, opp in stage_opps.head(4).iterrows():
                prob_color = "#28A745" if opp["probability"] >= 60 else "#FFC107" if opp["probability"] >= 30 else "#DC3545"
                st.markdown(f"""
                    <div style="background: white; padding: 0.75rem; border-radius: 6px; margin-bottom: 0.5rem; 
                                border-left: 3px solid {prob_color}; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
                        <div style="font-size: 0.8rem; font-weight: 500; color: #1E3A5F;">{opp['customer_name'][:20]}...</div>
                        <div style="font-size: 0.75rem; color: #6c757d;">${opp['expected_premium']:,.0f}</div>
                        <div style="font-size: 0.7rem; color: {prob_color};">{opp['probability']}% probability</div>
                    </div>
                """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.subheader("All Opportunities")
    
    st.dataframe(
        opportunities_df[[
            "opportunity_id", "customer_name", "opportunity_name", "stage", 
            "expected_premium", "probability", "producer", "expected_close_date"
        ]].sort_values("expected_close_date"),
        use_container_width=True,
        hide_index=True,
        column_config={
            "opportunity_id": st.column_config.TextColumn("ID", width="small"),
            "customer_name": st.column_config.TextColumn("Customer", width="medium"),
            "opportunity_name": st.column_config.TextColumn("Opportunity", width="large"),
            "stage": st.column_config.TextColumn("Stage", width="small"),
            "expected_premium": st.column_config.NumberColumn("Expected Premium", format="$%.0f"),
            "probability": st.column_config.ProgressColumn("Probability", min_value=0, max_value=100),
            "producer": st.column_config.TextColumn("Producer", width="medium"),
            "expected_close_date": st.column_config.DateColumn("Expected Close", width="small"),
        }
    )

with tab2:
    st.subheader("Customer Directory")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        cust_type = st.multiselect("Type", options=customers_df["type"].unique())
    with col2:
        cust_status = st.multiselect("Status", options=customers_df["status"].unique(), default=["Active"])
    with col3:
        cust_search = st.text_input("Search Customers")
    
    filtered_customers = customers_df.copy()
    if cust_type:
        filtered_customers = filtered_customers[filtered_customers["type"].isin(cust_type)]
    if cust_status:
        filtered_customers = filtered_customers[filtered_customers["status"].isin(cust_status)]
    if cust_search:
        filtered_customers = filtered_customers[filtered_customers["name"].str.contains(cust_search, case=False)]
    
    st.dataframe(
        filtered_customers[[
            "customer_id", "name", "type", "email", "phone", 
            "city", "state", "total_premium", "policies_count", "status"
        ]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "customer_id": st.column_config.TextColumn("ID", width="small"),
            "name": st.column_config.TextColumn("Name", width="medium"),
            "type": st.column_config.TextColumn("Type", width="small"),
            "email": st.column_config.TextColumn("Email", width="medium"),
            "phone": st.column_config.TextColumn("Phone", width="small"),
            "city": st.column_config.TextColumn("City", width="small"),
            "state": st.column_config.TextColumn("State", width="small"),
            "total_premium": st.column_config.NumberColumn("Total Premium", format="$%.0f"),
            "policies_count": st.column_config.NumberColumn("Policies", format="%d"),
            "status": st.column_config.TextColumn("Status", width="small"),
        }
    )

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pipeline by Stage")
        stage_data = opportunities_df.groupby("stage").agg({
            "opportunity_id": "count",
            "expected_premium": "sum"
        }).reset_index()
        stage_order = ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation", "Won", "Lost"]
        stage_data["stage"] = pd.Categorical(stage_data["stage"], categories=stage_order, ordered=True)
        stage_data = stage_data.sort_values("stage")
        
        fig = px.funnel(stage_data, x="opportunity_id", y="stage", color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Opportunities by Source")
        source_data = opportunities_df["source"].value_counts()
        fig = px.pie(values=source_data.values, names=source_data.index)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Producer Performance")
        producer_data = opportunities_df[opportunities_df["stage"] == "Won"].groupby("producer")["expected_premium"].sum().sort_values(ascending=True)
        fig = px.bar(x=producer_data.values, y=producer_data.index, orientation='h', color_discrete_sequence=['#28A745'])
        fig.update_layout(height=350, xaxis_title="Won Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Customer Distribution")
        cust_type_data = customers_df["type"].value_counts()
        fig = px.pie(values=cust_type_data.values, names=cust_type_data.index, hole=0.4,
                     color_discrete_sequence=['#1E3A5F', '#4A90A4'])
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Create New Opportunity")
    
    with st.form("new_opp_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            customer = st.selectbox("Customer", options=customers_df["name"].tolist())
            opp_name = st.text_input("Opportunity Name")
            opp_type = st.selectbox("Type", ["New Business", "Cross-sell", "Renewal", "Upsell"])
            expected_premium = st.number_input("Expected Premium", min_value=0.0, step=1000.0)
        
        with col2:
            source = st.selectbox("Source", ["Website", "Referral", "Cold Call", "Trade Show", "Social Media", "Partner"])
            producer = st.selectbox("Producer", [e["name"] for e in data["employees"].to_dict('records') if e["role"] == "Producer"])
            expected_close = st.date_input("Expected Close Date", datetime.now() + timedelta(days=30))
            notes = st.text_area("Notes")
        
        submitted = st.form_submit_button("Create Opportunity", use_container_width=True)
        if submitted:
            st.success(f"✅ Opportunity '{opp_name}' created successfully!")

# Sidebar
with st.sidebar:
    st.markdown("### Pipeline Summary")
    for stage in ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation"]:
        count = len(opportunities_df[opportunities_df["stage"] == stage])
        st.write(f"• {stage}: {count}")
    
    st.markdown("---")
    st.markdown("### Top Producers")
    top_producers = opportunities_df[opportunities_df["stage"] == "Won"].groupby("producer")["expected_premium"].sum().nlargest(3)
    for producer, value in top_producers.items():
        st.write(f"• {producer}: ${value:,.0f}")

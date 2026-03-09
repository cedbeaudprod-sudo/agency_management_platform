"""
Insurer Connectivity Page
Manage carrier relationships and automated information exchange.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Insurers | AMP", page_icon="🔗", layout="wide")

# Generate carrier data
@st.cache_data
def generate_carrier_data():
    carriers = [
        {"name": "Travelers", "rating": "A++", "status": "Connected", "policies": 234, "premium": 2456000, "commission_rate": 12.5},
        {"name": "Liberty Mutual", "rating": "A", "status": "Connected", "policies": 189, "premium": 1890000, "commission_rate": 11.0},
        {"name": "Hartford", "rating": "A+", "status": "Connected", "policies": 167, "premium": 1670000, "commission_rate": 12.0},
        {"name": "Chubb", "rating": "A++", "status": "Connected", "policies": 145, "premium": 2900000, "commission_rate": 10.5},
        {"name": "AIG", "rating": "A", "status": "Connected", "policies": 123, "premium": 1845000, "commission_rate": 11.5},
        {"name": "Zurich", "rating": "A+", "status": "Connected", "policies": 98, "premium": 1470000, "commission_rate": 12.0},
        {"name": "CNA", "rating": "A", "status": "Pending", "policies": 67, "premium": 871000, "commission_rate": 13.0},
        {"name": "Nationwide", "rating": "A+", "status": "Connected", "policies": 156, "premium": 1248000, "commission_rate": 11.0},
        {"name": "Progressive", "rating": "A+", "status": "Connected", "policies": 234, "premium": 936000, "commission_rate": 10.0},
        {"name": "State Farm", "rating": "A++", "status": "Not Connected", "policies": 0, "premium": 0, "commission_rate": 0},
        {"name": "Allstate", "rating": "A+", "status": "Not Connected", "policies": 0, "premium": 0, "commission_rate": 0},
        {"name": "USAA", "rating": "A++", "status": "Connected", "policies": 89, "premium": 712000, "commission_rate": 9.5},
        {"name": "Farmers", "rating": "A", "status": "Pending", "policies": 45, "premium": 450000, "commission_rate": 12.5},
        {"name": "American Family", "rating": "A", "status": "Connected", "policies": 78, "premium": 624000, "commission_rate": 11.5},
        {"name": "Erie Insurance", "rating": "A+", "status": "Connected", "policies": 112, "premium": 896000, "commission_rate": 13.0},
    ]
    return pd.DataFrame(carriers)

carriers_df = generate_carrier_data()

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">🔗 Insurer Connectivity</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Automated information exchange with carrier partners</p>
    </div>
""", unsafe_allow_html=True)

# KPIs
col1, col2, col3, col4 = st.columns(4)

connected = len(carriers_df[carriers_df["status"] == "Connected"])
total_policies = carriers_df["policies"].sum()
total_premium = carriers_df["premium"].sum()

with col1:
    st.metric("Connected Carriers", connected, f"of {len(carriers_df)}")
with col2:
    st.metric("Total Policies", f"{total_policies:,}")
with col3:
    st.metric("Total Premium", f"${total_premium:,.0f}")
with col4:
    avg_commission = carriers_df[carriers_df["status"] == "Connected"]["commission_rate"].mean()
    st.metric("Avg Commission Rate", f"{avg_commission:.1f}%")

st.markdown("---")

# Main content
tab1, tab2, tab3 = st.tabs(["🏢 Carrier Directory", "📊 Analytics", "🔧 Connectivity"])

with tab1:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        status_filter = st.multiselect("Connection Status", options=carriers_df["status"].unique())
    with col2:
        rating_filter = st.multiselect("AM Best Rating", options=carriers_df["rating"].unique())
    with col3:
        search = st.text_input("🔍 Search Carriers")
    
    filtered_carriers = carriers_df.copy()
    if status_filter:
        filtered_carriers = filtered_carriers[filtered_carriers["status"].isin(status_filter)]
    if rating_filter:
        filtered_carriers = filtered_carriers[filtered_carriers["rating"].isin(rating_filter)]
    if search:
        filtered_carriers = filtered_carriers[filtered_carriers["name"].str.contains(search, case=False)]
    
    st.dataframe(
        filtered_carriers.sort_values("premium", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "name": st.column_config.TextColumn("Carrier", width="medium"),
            "rating": st.column_config.TextColumn("AM Best", width="small"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "policies": st.column_config.NumberColumn("Policies", format="%d"),
            "premium": st.column_config.NumberColumn("Premium", format="$%.0f"),
            "commission_rate": st.column_config.NumberColumn("Commission %", format="%.1f%%"),
        }
    )
    
    st.markdown("---")
    
    # Carrier cards
    st.subheader("Top Carriers by Premium")
    
    top_carriers = carriers_df.nlargest(4, "premium")
    cols = st.columns(4)
    
    for i, (_, carrier) in enumerate(top_carriers.iterrows()):
        with cols[i]:
            status_color = "#28A745" if carrier["status"] == "Connected" else "#FFC107" if carrier["status"] == "Pending" else "#DC3545"
            
            st.markdown(f"""
                <div style="background: white; padding: 1.25rem; border-radius: 10px; 
                            box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;
                            border-top: 4px solid {status_color};">
                    <div style="font-size: 1.25rem; font-weight: 600; color: #1E3A5F;">{carrier['name']}</div>
                    <div style="font-size: 0.875rem; color: #6c757d; margin: 0.5rem 0;">
                        Rating: {carrier['rating']} • {carrier['status']}
                    </div>
                    <div style="font-size: 1.5rem; font-weight: 700; color: #4A90A4;">${carrier['premium']:,.0f}</div>
                    <div style="font-size: 0.75rem; color: #6c757d;">{carrier['policies']} policies</div>
                </div>
            """, unsafe_allow_html=True)

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Premium by Carrier")
        premium_data = carriers_df[carriers_df["premium"] > 0].sort_values("premium", ascending=True)
        fig = px.bar(x=premium_data["premium"], y=premium_data["name"], orientation='h',
                     color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=450, xaxis_title="Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Connection Status")
        status_data = carriers_df["status"].value_counts()
        colors = {"Connected": "#28A745", "Pending": "#FFC107", "Not Connected": "#DC3545"}
        fig = px.pie(values=status_data.values, names=status_data.index,
                     color=status_data.index, color_discrete_map=colors)
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Policy Distribution")
        policy_data = carriers_df[carriers_df["policies"] > 0].sort_values("policies", ascending=True)
        fig = px.bar(x=policy_data["policies"], y=policy_data["name"], orientation='h',
                     color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=400, xaxis_title="Policies", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Commission Rates Comparison")
        comm_data = carriers_df[carriers_df["commission_rate"] > 0].sort_values("commission_rate", ascending=False)
        fig = px.bar(x=comm_data["name"], y=comm_data["commission_rate"], color_discrete_sequence=['#28A745'])
        fig.update_layout(height=400, xaxis_title="", yaxis_title="Commission %")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Carrier Connectivity Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔌 Connect New Carrier")
        
        not_connected = carriers_df[carriers_df["status"] == "Not Connected"]["name"].tolist()
        
        selected_carrier = st.selectbox("Select Carrier", options=not_connected)
        api_key = st.text_input("API Key", type="password")
        agency_code = st.text_input("Agency Code")
        
        if st.button("Connect Carrier", use_container_width=True):
            st.success(f"✅ Connection request sent to {selected_carrier}")
    
    with col2:
        st.markdown("### 📥 Download Activity")
        
        st.info("📊 Recent downloads from connected carriers")
        
        downloads = [
            {"carrier": "Travelers", "type": "Policy Download", "count": 23, "time": "2 hours ago"},
            {"carrier": "Hartford", "type": "Commission Statement", "count": 1, "time": "4 hours ago"},
            {"carrier": "Liberty Mutual", "type": "Policy Download", "count": 15, "time": "6 hours ago"},
            {"carrier": "Chubb", "type": "Claims Update", "count": 5, "time": "Yesterday"},
            {"carrier": "Nationwide", "type": "Policy Download", "count": 18, "time": "Yesterday"},
        ]
        
        for d in downloads:
            st.markdown(f"""
                <div style="background: #F8F9FA; padding: 0.5rem 1rem; border-radius: 6px; margin-bottom: 0.5rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <span style="font-weight: 500;">{d['carrier']}</span>
                            <span style="color: #6c757d;"> - {d['type']}</span>
                        </div>
                        <div style="font-size: 0.75rem; color: #6c757d;">{d['time']}</div>
                    </div>
                    <div style="font-size: 0.8rem; color: #4A90A4;">{d['count']} documents</div>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.subheader("🔄 Sync Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Auto-Download**")
        st.checkbox("Policy Documents", value=True)
        st.checkbox("Commission Statements", value=True)
        st.checkbox("Claims Updates", value=True)
        st.checkbox("Endorsements", value=True)
    
    with col2:
        st.markdown("**Sync Frequency**")
        st.selectbox("Policy Downloads", ["Real-time", "Hourly", "Daily", "Weekly"])
        st.selectbox("Commission Statements", ["Daily", "Weekly", "Monthly"])
        st.selectbox("Claims Updates", ["Real-time", "Hourly", "Daily"])
    
    with col3:
        st.markdown("**Notifications**")
        st.checkbox("Email on new downloads", value=True)
        st.checkbox("Alert on sync errors", value=True)
        st.checkbox("Weekly summary report", value=False)

# Sidebar
with st.sidebar:
    st.markdown("### Connection Status")
    
    for status in ["Connected", "Pending", "Not Connected"]:
        count = len(carriers_df[carriers_df["status"] == status])
        color = "#28A745" if status == "Connected" else "#FFC107" if status == "Pending" else "#DC3545"
        st.markdown(f"<span style='color: {color};'>●</span> {status}: {count}", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### Last Sync")
    st.write("📅 Today at 2:45 PM")
    st.write("📄 156 documents downloaded")
    
    if st.button("🔄 Sync Now", use_container_width=True):
        st.success("Sync initiated...")

"""
Quotes & Market Access Page
Create and manage insurance quotes across multiple carriers.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Quotes | AMP", page_icon="📝", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
quotes_df = data["quotes"]
customers_df = data["customers"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">📝 Quotes & Market Access</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Create quotes and access markets efficiently with reduced data entry</p>
    </div>
""", unsafe_allow_html=True)

# Filters
col1, col2, col3, col4 = st.columns(4)

with col1:
    status_filter = st.multiselect("Status", options=quotes_df["status"].unique())
with col2:
    lob_filter = st.multiselect("Line of Business", options=quotes_df["line_of_business"].unique())
with col3:
    carrier_filter = st.multiselect("Carrier", options=quotes_df["carrier"].unique())
with col4:
    search = st.text_input("🔍 Search")

filtered_df = quotes_df.copy()
if status_filter:
    filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]
if lob_filter:
    filtered_df = filtered_df[filtered_df["line_of_business"].isin(lob_filter)]
if carrier_filter:
    filtered_df = filtered_df[filtered_df["carrier"].isin(carrier_filter)]
if search:
    filtered_df = filtered_df[filtered_df["customer_name"].str.contains(search, case=False)]

st.markdown("---")

# KPIs
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Quotes", len(filtered_df))
with col2:
    total_quoted = filtered_df["quoted_premium"].sum()
    st.metric("Total Quoted", f"${total_quoted:,.0f}")
with col3:
    accepted = len(filtered_df[filtered_df["status"] == "Accepted"])
    st.metric("Accepted", accepted)
with col4:
    pending = len(filtered_df[filtered_df["status"].isin(["Draft", "Submitted"])])
    st.metric("Pending", pending)
with col5:
    conversion = (accepted / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
    st.metric("Conversion Rate", f"{conversion:.1f}%")

st.markdown("---")

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["📋 Quote List", "➕ New Quote", "📊 Analytics", "🔄 Multi-Carrier"])

with tab1:
    col1, col2, col3 = st.columns([1, 1, 8])
    with col1:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
            st.rerun()
    with col2:
        if st.button("📥 Export"):
            st.download_button("Download CSV", filtered_df.to_csv(index=False), "quotes.csv", "text/csv")
    
    st.dataframe(
        filtered_df[[
            "quote_id", "customer_name", "policy_type", "line_of_business",
            "carrier", "quoted_premium", "status", "created_date", "expiry_date"
        ]].sort_values("created_date", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "quote_id": st.column_config.TextColumn("Quote ID", width="small"),
            "customer_name": st.column_config.TextColumn("Customer", width="medium"),
            "policy_type": st.column_config.TextColumn("Type", width="small"),
            "line_of_business": st.column_config.TextColumn("LOB", width="small"),
            "carrier": st.column_config.TextColumn("Carrier", width="small"),
            "quoted_premium": st.column_config.NumberColumn("Premium", format="$%.2f"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "created_date": st.column_config.DateColumn("Created", width="small"),
            "expiry_date": st.column_config.DateColumn("Expires", width="small"),
        }
    )

with tab2:
    st.subheader("Create New Quote")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### Customer Information")
        customer_type = st.radio("Customer Type", ["Existing", "New"], horizontal=True)
        
        if customer_type == "Existing":
            customer = st.selectbox("Select Customer", options=customers_df["name"].tolist())
        else:
            with st.expander("New Customer Details", expanded=True):
                new_name = st.text_input("Name")
                new_email = st.text_input("Email")
                new_phone = st.text_input("Phone")
                new_address = st.text_input("Address")
    
    with col2:
        st.markdown("#### Quote Details")
        line_of_business = st.selectbox("Line of Business", ["Personal", "Commercial"])
        
        if line_of_business == "Personal":
            policy_type = st.selectbox("Policy Type", ["Auto", "Homeowners", "Renters", "Umbrella", "Motorcycle"])
        else:
            policy_type = st.selectbox("Policy Type", ["General Liability", "Professional Liability", "Workers Comp", "Commercial Auto", "Property", "Cyber"])
        
        effective_date = st.date_input("Effective Date", datetime.now())
        carriers = st.multiselect("Select Carriers", options=data["carriers"]["carrier"].tolist(), default=["Travelers", "Hartford"])
    
    st.markdown("---")
    st.markdown("#### Coverage Details")
    
    if policy_type == "Auto":
        col1, col2, col3 = st.columns(3)
        with col1:
            liability_limit = st.selectbox("Liability Limit", ["100/300/100", "250/500/250", "500/500/500", "1M/1M/1M"])
            collision_ded = st.selectbox("Collision Deductible", ["$250", "$500", "$1,000", "$2,500"])
        with col2:
            comp_ded = st.selectbox("Comprehensive Deductible", ["$250", "$500", "$1,000", "$2,500"])
            um_uim = st.checkbox("UM/UIM Coverage", value=True)
        with col3:
            rental = st.checkbox("Rental Reimbursement", value=True)
            roadside = st.checkbox("Roadside Assistance", value=True)
    
    elif policy_type == "Homeowners":
        col1, col2, col3 = st.columns(3)
        with col1:
            dwelling = st.number_input("Dwelling Coverage", min_value=0, step=10000, value=300000)
            other_structures = st.number_input("Other Structures", min_value=0, step=1000, value=30000)
        with col2:
            personal_property = st.number_input("Personal Property", min_value=0, step=5000, value=150000)
            liability = st.selectbox("Liability", ["$100,000", "$300,000", "$500,000", "$1,000,000"])
        with col3:
            deductible = st.selectbox("Deductible", ["$500", "$1,000", "$2,500", "$5,000"])
            med_pay = st.selectbox("Med Pay", ["$1,000", "$2,500", "$5,000"])
    
    else:
        col1, col2 = st.columns(2)
        with col1:
            gl_limit = st.selectbox("General Liability Limit", ["$1M/$2M", "$2M/$4M", "$5M/$5M"])
            deductible = st.selectbox("Deductible", ["$1,000", "$2,500", "$5,000", "$10,000"])
        with col2:
            revenue = st.number_input("Annual Revenue", min_value=0, step=10000, value=1000000)
            employees = st.number_input("Number of Employees", min_value=1, value=10)
    
    st.markdown("---")
    
    if st.button("🚀 Generate Quotes", use_container_width=True, type="primary"):
        with st.spinner("Generating quotes from selected carriers..."):
            import time
            time.sleep(1.5)
        
        st.success("✅ Quotes generated successfully!")
        
        # Simulated quotes
        st.markdown("#### Quote Results")
        quote_results = pd.DataFrame({
            "Carrier": carriers if carriers else ["Travelers", "Hartford"],
            "Annual Premium": [f"${x:,.2f}" for x in [2450.00, 2675.00, 2890.00, 3100.00][:len(carriers) if carriers else 2]],
            "Monthly Payment": [f"${x:,.2f}" for x in [204.17, 222.92, 240.83, 258.33][:len(carriers) if carriers else 2]],
            "Coverage Score": ["⭐⭐⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐"][:len(carriers) if carriers else 2],
            "Action": ["Select"] * (len(carriers) if carriers else 2)
        })
        st.dataframe(quote_results, use_container_width=True, hide_index=True)

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quotes by Status")
        status_data = filtered_df["status"].value_counts()
        colors = {"Accepted": "#28A745", "Submitted": "#4A90A4", "Draft": "#FFC107", "Declined": "#DC3545", "Expired": "#6C757D"}
        fig = px.pie(values=status_data.values, names=status_data.index, 
                     color=status_data.index, color_discrete_map=colors)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Premium by Carrier")
        carrier_premium = filtered_df.groupby("carrier")["quoted_premium"].sum().sort_values(ascending=True)
        fig = px.bar(x=carrier_premium.values, y=carrier_premium.index, orientation='h', color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=350, xaxis_title="Quoted Premium", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quote Volume Trend")
        filtered_df["month"] = pd.to_datetime(filtered_df["created_date"]).dt.to_period('M').astype(str)
        monthly = filtered_df.groupby("month").size()
        fig = px.line(x=monthly.index, y=monthly.values, markers=True)
        fig.update_layout(height=300, xaxis_title="Month", yaxis_title="Quotes")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Conversion by LOB")
        lob_conv = filtered_df.groupby("line_of_business").apply(
            lambda x: len(x[x["status"] == "Accepted"]) / len(x) * 100 if len(x) > 0 else 0
        )
        fig = px.bar(x=lob_conv.index, y=lob_conv.values, color_discrete_sequence=['#28A745'])
        fig.update_layout(height=300, xaxis_title="", yaxis_title="Conversion %")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Multi-Carrier Quote Comparison")
    st.info("🔗 This feature connects to multiple carrier systems to provide real-time comparative quotes.")
    
    st.markdown("#### Select Carriers for Comparison")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.checkbox("Travelers", value=True)
        st.checkbox("Liberty Mutual", value=True)
        st.checkbox("Hartford", value=True)
    with col2:
        st.checkbox("Chubb", value=False)
        st.checkbox("AIG", value=False)
        st.checkbox("Zurich", value=False)
    with col3:
        st.checkbox("Nationwide", value=False)
        st.checkbox("Progressive", value=True)
        st.checkbox("State Farm", value=False)
    
    if st.button("Compare Quotes", use_container_width=True):
        st.markdown("#### Comparison Results")
        
        comparison_df = pd.DataFrame({
            "Carrier": ["Travelers", "Liberty Mutual", "Hartford", "Progressive"],
            "Premium": ["$2,450", "$2,675", "$2,890", "$2,350"],
            "Deductible": ["$500", "$500", "$1,000", "$500"],
            "Coverage": ["Full", "Full", "Standard", "Full"],
            "Carrier Rating": ["A++", "A", "A+", "A+"],
            "Recommendation": ["⭐ Best Value", "Good Option", "Higher Premium", "⭐ Lowest Price"]
        })
        
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)

# Sidebar
with st.sidebar:
    st.markdown("### Quote Summary")
    st.metric("Active Quotes", len(filtered_df[filtered_df["status"].isin(["Draft", "Submitted"])]))
    st.metric("This Month", len(filtered_df[pd.to_datetime(filtered_df["created_date"]).dt.month == datetime.now().month]))
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    st.button("📝 Personal Lines Quote", use_container_width=True)
    st.button("🏢 Commercial Quote", use_container_width=True)
    st.button("📋 Quote Templates", use_container_width=True)

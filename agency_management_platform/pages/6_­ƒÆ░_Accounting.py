"""
Accounting & Finance Page
Manage invoices, commissions, payments, and financial reporting.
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

st.set_page_config(page_title="Accounting | AMP", page_icon="💰", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
invoices_df = data["invoices"]
commissions_df = data["commissions"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">💰 Accounting & Finance</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Integrated accounting built specifically for insurance agencies</p>
    </div>
""", unsafe_allow_html=True)

# KPIs
col1, col2, col3, col4, col5 = st.columns(5)

total_invoiced = invoices_df["amount"].sum()
total_paid = invoices_df[invoices_df["status"] == "Paid"]["amount"].sum()
total_pending = invoices_df[invoices_df["status"] == "Pending"]["amount"].sum()
total_overdue = invoices_df[invoices_df["status"] == "Overdue"]["amount"].sum()
total_commission = commissions_df["commission_amount"].sum()

with col1:
    st.metric("Total Invoiced", f"${total_invoiced:,.0f}")
with col2:
    st.metric("Collected", f"${total_paid:,.0f}", f"{(total_paid/total_invoiced*100):.1f}%")
with col3:
    st.metric("Pending", f"${total_pending:,.0f}")
with col4:
    st.metric("Overdue", f"${total_overdue:,.0f}", delta_color="inverse")
with col5:
    st.metric("Commission Earned", f"${total_commission:,.0f}")

st.markdown("---")

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["📄 Invoices", "💵 Commissions", "📊 Reports", "➕ New Invoice"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        status_filter = st.multiselect("Status", options=invoices_df["status"].unique())
    with col2:
        date_filter = st.selectbox("Period", ["All Time", "This Month", "Last Month", "This Quarter", "This Year"])
    with col3:
        search = st.text_input("🔍 Search")
    with col4:
        sort_by = st.selectbox("Sort By", ["Due Date", "Amount", "Invoice Date"])
    
    filtered_inv = invoices_df.copy()
    if status_filter:
        filtered_inv = filtered_inv[filtered_inv["status"].isin(status_filter)]
    if search:
        filtered_inv = filtered_inv[filtered_inv["customer_name"].str.contains(search, case=False)]
    
    st.dataframe(
        filtered_inv[[
            "invoice_id", "policy_id", "customer_name", "amount", 
            "invoice_date", "due_date", "status", "payment_method"
        ]].sort_values("due_date", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "invoice_id": st.column_config.TextColumn("Invoice ID", width="small"),
            "policy_id": st.column_config.TextColumn("Policy ID", width="small"),
            "customer_name": st.column_config.TextColumn("Customer", width="medium"),
            "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
            "invoice_date": st.column_config.DateColumn("Invoice Date", width="small"),
            "due_date": st.column_config.DateColumn("Due Date", width="small"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "payment_method": st.column_config.TextColumn("Payment Method", width="small"),
        }
    )

with tab2:
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("Commission Statements")
        
        comm_filtered = commissions_df.copy()
        
        st.dataframe(
            comm_filtered[[
                "commission_id", "policy_id", "customer_name", "carrier",
                "premium", "commission_rate", "commission_amount", "status", "account_manager"
            ]].sort_values("commission_amount", ascending=False),
            use_container_width=True,
            hide_index=True,
            column_config={
                "commission_id": st.column_config.TextColumn("ID", width="small"),
                "policy_id": st.column_config.TextColumn("Policy", width="small"),
                "customer_name": st.column_config.TextColumn("Customer", width="medium"),
                "carrier": st.column_config.TextColumn("Carrier", width="small"),
                "premium": st.column_config.NumberColumn("Premium", format="$%.2f"),
                "commission_rate": st.column_config.NumberColumn("Rate", format="%.1f%%"),
                "commission_amount": st.column_config.NumberColumn("Commission", format="$%.2f"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "account_manager": st.column_config.TextColumn("Account Manager", width="medium"),
            }
        )
    
    with col2:
        st.subheader("Summary")
        
        earned = commissions_df[commissions_df["status"] == "Earned"]["commission_amount"].sum()
        pending = commissions_df[commissions_df["status"] == "Pending"]["commission_amount"].sum()
        paid = commissions_df[commissions_df["status"] == "Paid"]["commission_amount"].sum()
        
        st.metric("Earned", f"${earned:,.0f}")
        st.metric("Pending", f"${pending:,.0f}")
        st.metric("Paid", f"${paid:,.0f}")
        
        st.markdown("---")
        st.markdown("**By Carrier**")
        carrier_comm = commissions_df.groupby("carrier")["commission_amount"].sum().nlargest(5)
        for carrier, amount in carrier_comm.items():
            st.write(f"• {carrier}: ${amount:,.0f}")

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Revenue by Month")
        invoices_df["month"] = pd.to_datetime(invoices_df["invoice_date"]).dt.to_period('M').astype(str)
        monthly_rev = invoices_df.groupby("month")["amount"].sum()
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=monthly_rev.index, y=monthly_rev.values, marker_color='#1E3A5F'))
        fig.update_layout(height=350, xaxis_title="Month", yaxis_title="Revenue")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Payment Status Distribution")
        status_dist = invoices_df["status"].value_counts()
        colors = {"Paid": "#28A745", "Pending": "#FFC107", "Overdue": "#DC3545", "Cancelled": "#6C757D"}
        fig = px.pie(values=status_dist.values, names=status_dist.index,
                     color=status_dist.index, color_discrete_map=colors)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Commission by Account Manager")
        am_comm = commissions_df.groupby("account_manager")["commission_amount"].sum().sort_values(ascending=True)
        fig = px.bar(x=am_comm.values, y=am_comm.index, orientation='h', color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=350, xaxis_title="Commission", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Aging Report")
        today = datetime.now()
        invoices_df["days_outstanding"] = (today - pd.to_datetime(invoices_df["due_date"])).dt.days
        
        aging_buckets = {
            "Current": len(invoices_df[(invoices_df["days_outstanding"] <= 0) & (invoices_df["status"] != "Paid")]),
            "1-30 Days": len(invoices_df[(invoices_df["days_outstanding"] > 0) & (invoices_df["days_outstanding"] <= 30)]),
            "31-60 Days": len(invoices_df[(invoices_df["days_outstanding"] > 30) & (invoices_df["days_outstanding"] <= 60)]),
            "61-90 Days": len(invoices_df[(invoices_df["days_outstanding"] > 60) & (invoices_df["days_outstanding"] <= 90)]),
            "90+ Days": len(invoices_df[invoices_df["days_outstanding"] > 90]),
        }
        
        fig = px.bar(x=list(aging_buckets.keys()), y=list(aging_buckets.values()),
                     color=list(aging_buckets.keys()),
                     color_discrete_map={"Current": "#28A745", "1-30 Days": "#FFC107", 
                                        "31-60 Days": "#FD7E14", "61-90 Days": "#DC3545", "90+ Days": "#721C24"})
        fig.update_layout(height=350, xaxis_title="", yaxis_title="Invoices", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Create New Invoice")
    
    with st.form("new_invoice_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            customer = st.selectbox("Customer", options=data["customers"]["name"].tolist())
            policy = st.selectbox("Policy", options=data["policies"]["policy_id"].tolist())
            amount = st.number_input("Amount", min_value=0.0, step=100.0)
            invoice_date = st.date_input("Invoice Date", datetime.now())
        
        with col2:
            due_date = st.date_input("Due Date", datetime.now() + timedelta(days=30))
            payment_terms = st.selectbox("Payment Terms", ["Net 30", "Net 15", "Due on Receipt", "Net 60"])
            notes = st.text_area("Notes")
        
        submitted = st.form_submit_button("Create Invoice", use_container_width=True)
        if submitted:
            st.success("✅ Invoice created successfully!")

# Sidebar
with st.sidebar:
    st.markdown("### Financial Summary")
    st.metric("Total Revenue", f"${total_invoiced:,.0f}")
    st.metric("Collection Rate", f"{(total_paid/total_invoiced*100):.1f}%")
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    st.button("📄 Create Invoice", use_container_width=True)
    st.button("💵 Record Payment", use_container_width=True)
    st.button("📊 Run Report", use_container_width=True)

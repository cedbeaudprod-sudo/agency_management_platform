"""
Document Management Page
Manage, organize, and secure documents across the agency.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Documents | AMP", page_icon="📁", layout="wide")

# Generate sample document data
@st.cache_data
def generate_documents():
    doc_types = ["Policy Document", "Application", "Endorsement", "Certificate", "Claims Form", 
                 "Invoice", "Quote", "Correspondence", "ID Card", "Declaration Page"]
    customers = get_all_sample_data()["customers"]["name"].tolist()[:30]
    
    documents = []
    for i in range(1, 101):
        documents.append({
            "doc_id": f"DOC-{i:05d}",
            "name": f"{random.choice(doc_types)} - {random.choice(customers)[:20]}",
            "type": random.choice(doc_types),
            "folder": random.choice(["Policies", "Claims", "Applications", "Certificates", "Correspondence", "Invoices"]),
            "customer": random.choice(customers),
            "size": f"{random.randint(50, 5000)} KB",
            "uploaded_by": random.choice(["Sarah Johnson", "Michael Chen", "Emily Rodriguez", "James Wilson"]),
            "uploaded_date": datetime.now() - timedelta(days=random.randint(0, 365)),
            "version": random.choice(["1.0", "1.1", "2.0", "2.1", "3.0"]),
            "status": random.choice(["Active", "Archived", "Draft"]),
        })
    return pd.DataFrame(documents)

documents_df = generate_documents()

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">📁 Document Management</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Streamlined management, organization, and security of all agency documents</p>
    </div>
""", unsafe_allow_html=True)

# KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Documents", len(documents_df))
with col2:
    st.metric("Active", len(documents_df[documents_df["status"] == "Active"]))
with col3:
    this_month = len(documents_df[pd.to_datetime(documents_df["uploaded_date"]).dt.month == datetime.now().month])
    st.metric("Uploaded This Month", this_month)
with col4:
    folders = documents_df["folder"].nunique()
    st.metric("Folders", folders)

st.markdown("---")

# Main content
col1, col2 = st.columns([1, 3])

# Folder navigation (left sidebar)
with col1:
    st.markdown("### 📂 Folders")
    
    folders = ["All Documents"] + sorted(documents_df["folder"].unique().tolist())
    selected_folder = st.radio("", folders, label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    uploaded_file = st.file_uploader("Upload Document", type=["pdf", "docx", "xlsx", "png", "jpg"])
    if uploaded_file:
        st.success(f"✅ '{uploaded_file.name}' ready to upload")
        if st.button("Confirm Upload"):
            st.success("Document uploaded successfully!")
    
    if st.button("📁 Create Folder", use_container_width=True):
        new_folder = st.text_input("Folder Name")
        if new_folder:
            st.success(f"Folder '{new_folder}' created!")

# Document list (main area)
with col2:
    # Filters
    col_a, col_b, col_c, col_d = st.columns(4)
    
    with col_a:
        type_filter = st.multiselect("Document Type", options=documents_df["type"].unique())
    with col_b:
        status_filter = st.multiselect("Status", options=documents_df["status"].unique())
    with col_c:
        date_filter = st.selectbox("Date Range", ["All Time", "Today", "This Week", "This Month", "This Year"])
    with col_d:
        search = st.text_input("🔍 Search Documents")
    
    # Apply filters
    filtered_df = documents_df.copy()
    
    if selected_folder != "All Documents":
        filtered_df = filtered_df[filtered_df["folder"] == selected_folder]
    if type_filter:
        filtered_df = filtered_df[filtered_df["type"].isin(type_filter)]
    if status_filter:
        filtered_df = filtered_df[filtered_df["status"].isin(status_filter)]
    if search:
        filtered_df = filtered_df[
            filtered_df["name"].str.contains(search, case=False) |
            filtered_df["customer"].str.contains(search, case=False)
        ]
    
    # Action buttons
    col_x, col_y, col_z = st.columns([1, 1, 8])
    with col_x:
        if st.button("🔄 Refresh"):
            st.cache_data.clear()
            st.rerun()
    with col_y:
        view_mode = st.selectbox("View", ["List", "Grid"], label_visibility="collapsed")
    
    st.markdown(f"**{len(filtered_df)} documents**")
    
    if view_mode == "List":
        st.dataframe(
            filtered_df[[
                "doc_id", "name", "type", "folder", "customer", 
                "size", "uploaded_by", "uploaded_date", "version", "status"
            ]].sort_values("uploaded_date", ascending=False),
            use_container_width=True,
            hide_index=True,
            column_config={
                "doc_id": st.column_config.TextColumn("ID", width="small"),
                "name": st.column_config.TextColumn("Document Name", width="large"),
                "type": st.column_config.TextColumn("Type", width="small"),
                "folder": st.column_config.TextColumn("Folder", width="small"),
                "customer": st.column_config.TextColumn("Customer", width="medium"),
                "size": st.column_config.TextColumn("Size", width="small"),
                "uploaded_by": st.column_config.TextColumn("Uploaded By", width="medium"),
                "uploaded_date": st.column_config.DateColumn("Date", width="small"),
                "version": st.column_config.TextColumn("Version", width="small"),
                "status": st.column_config.TextColumn("Status", width="small"),
            }
        )
    else:
        # Grid view
        cols = st.columns(4)
        for i, (_, doc) in enumerate(filtered_df.head(12).iterrows()):
            with cols[i % 4]:
                icon = "📄" if doc["type"] in ["Policy Document", "Application"] else "📋" if doc["type"] == "Certificate" else "📑"
                st.markdown(f"""
                    <div style="background: white; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;
                                border: 1px solid #E9ECEF; text-align: center;">
                        <div style="font-size: 2rem;">{icon}</div>
                        <div style="font-size: 0.8rem; font-weight: 500; color: #1E3A5F; 
                                    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                            {doc['name'][:25]}...
                        </div>
                        <div style="font-size: 0.7rem; color: #6c757d;">{doc['type']}</div>
                        <div style="font-size: 0.7rem; color: #6c757d;">{doc['size']}</div>
                    </div>
                """, unsafe_allow_html=True)

# Document details panel
st.markdown("---")
st.subheader("📋 Document Details")

selected_doc = st.selectbox("Select Document to View Details", options=filtered_df["doc_id"].tolist())

if selected_doc:
    doc = filtered_df[filtered_df["doc_id"] == selected_doc].iloc[0]
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Document Information**")
        st.write(f"**Name:** {doc['name']}")
        st.write(f"**Type:** {doc['type']}")
        st.write(f"**Folder:** {doc['folder']}")
        st.write(f"**Size:** {doc['size']}")
    
    with col2:
        st.markdown("**Metadata**")
        st.write(f"**Customer:** {doc['customer']}")
        st.write(f"**Uploaded By:** {doc['uploaded_by']}")
        st.write(f"**Date:** {doc['uploaded_date'].strftime('%Y-%m-%d')}")
        st.write(f"**Version:** {doc['version']}")
    
    with col3:
        st.markdown("**Actions**")
        st.button("📥 Download", key="download")
        st.button("✏️ Edit", key="edit")
        st.button("📋 Copy Link", key="copy")
        st.button("🗑️ Delete", key="delete")

# Sidebar
with st.sidebar:
    st.markdown("### Storage Usage")
    used = 2.4
    total = 10
    st.progress(used / total)
    st.write(f"{used} GB of {total} GB used")
    
    st.markdown("---")
    st.markdown("### Recent Activity")
    for i in range(5):
        doc = documents_df.iloc[i]
        st.write(f"• {doc['name'][:30]}...")
        st.caption(f"  {doc['uploaded_date'].strftime('%m/%d/%Y')}")

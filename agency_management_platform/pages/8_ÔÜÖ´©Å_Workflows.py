"""
Workflows & Process Automation Page
Manage tasks, workflows, and automate business processes.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data.sample_data import get_all_sample_data

st.set_page_config(page_title="Workflows | AMP", page_icon="⚙️", layout="wide")

@st.cache_data(ttl=3600)
def load_data():
    return get_all_sample_data()

data = load_data()
tasks_df = data["tasks"]

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">⚙️ Workflows & Process Automation</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Automate and manage workflows to ensure consistency across all users and locations</p>
    </div>
""", unsafe_allow_html=True)

# KPIs
col1, col2, col3, col4, col5 = st.columns(5)

open_tasks = len(tasks_df[tasks_df["status"] == "Open"])
in_progress = len(tasks_df[tasks_df["status"] == "In Progress"])
completed = len(tasks_df[tasks_df["status"] == "Completed"])
overdue = len(tasks_df[(tasks_df["status"] != "Completed") & (pd.to_datetime(tasks_df["due_date"]) < datetime.now())])

with col1:
    st.metric("Open Tasks", open_tasks)
with col2:
    st.metric("In Progress", in_progress)
with col3:
    st.metric("Completed", completed)
with col4:
    st.metric("Overdue", overdue, delta_color="inverse")
with col5:
    completion_rate = (completed / len(tasks_df) * 100) if len(tasks_df) > 0 else 0
    st.metric("Completion Rate", f"{completion_rate:.0f}%")

st.markdown("---")

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["📋 Task Board", "📊 Analytics", "🔄 Workflows", "➕ New Task"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        priority_filter = st.multiselect("Priority", options=tasks_df["priority"].unique())
    with col2:
        type_filter = st.multiselect("Task Type", options=tasks_df["task_type"].unique())
    with col3:
        assignee_filter = st.multiselect("Assigned To", options=tasks_df["assigned_to"].unique())
    with col4:
        view_mode = st.selectbox("View", ["Kanban", "List"])
    
    filtered_tasks = tasks_df.copy()
    if priority_filter:
        filtered_tasks = filtered_tasks[filtered_tasks["priority"].isin(priority_filter)]
    if type_filter:
        filtered_tasks = filtered_tasks[filtered_tasks["task_type"].isin(type_filter)]
    if assignee_filter:
        filtered_tasks = filtered_tasks[filtered_tasks["assigned_to"].isin(assignee_filter)]
    
    if view_mode == "Kanban":
        # Kanban board
        statuses = ["Open", "In Progress", "On Hold", "Completed"]
        cols = st.columns(len(statuses))
        
        for i, status in enumerate(statuses):
            with cols[i]:
                status_tasks = filtered_tasks[filtered_tasks["status"] == status]
                
                status_colors = {"Open": "#DC3545", "In Progress": "#FFC107", "On Hold": "#6C757D", "Completed": "#28A745"}
                
                st.markdown(f"""
                    <div style="background: {status_colors[status]}20; padding: 0.75rem; border-radius: 8px; 
                                margin-bottom: 0.5rem; border-left: 4px solid {status_colors[status]};">
                        <div style="font-weight: 600; color: {status_colors[status]};">{status}</div>
                        <div style="font-size: 0.875rem; color: #6c757d;">{len(status_tasks)} tasks</div>
                    </div>
                """, unsafe_allow_html=True)
                
                for _, task in status_tasks.head(5).iterrows():
                    priority_colors = {"High": "#DC3545", "Medium": "#FFC107", "Low": "#28A745"}
                    
                    st.markdown(f"""
                        <div style="background: white; padding: 0.75rem; border-radius: 6px; margin-bottom: 0.5rem;
                                    box-shadow: 0 1px 3px rgba(0,0,0,0.1); border-left: 3px solid {priority_colors[task['priority']]};">
                            <div style="font-size: 0.8rem; font-weight: 500; color: #1E3A5F;">{task['title'][:35]}...</div>
                            <div style="font-size: 0.7rem; color: #6c757d; margin-top: 0.25rem;">
                                👤 {task['assigned_to'].split()[0]} • 📅 {task['due_date'].strftime('%m/%d')}
                            </div>
                            <div style="font-size: 0.65rem; color: {priority_colors[task['priority']]}; margin-top: 0.25rem;">
                                {task['priority']} Priority
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
    else:
        # List view
        st.dataframe(
            filtered_tasks[[
                "task_id", "title", "task_type", "priority", "status", 
                "assigned_to", "due_date", "created_date"
            ]].sort_values("due_date"),
            use_container_width=True,
            hide_index=True,
            column_config={
                "task_id": st.column_config.TextColumn("ID", width="small"),
                "title": st.column_config.TextColumn("Task", width="large"),
                "task_type": st.column_config.TextColumn("Type", width="small"),
                "priority": st.column_config.TextColumn("Priority", width="small"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "assigned_to": st.column_config.TextColumn("Assigned To", width="medium"),
                "due_date": st.column_config.DateColumn("Due Date", width="small"),
                "created_date": st.column_config.DateColumn("Created", width="small"),
            }
        )

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Tasks by Status")
        status_data = tasks_df["status"].value_counts()
        colors = {"Open": "#DC3545", "In Progress": "#FFC107", "Completed": "#28A745", "On Hold": "#6C757D"}
        fig = px.pie(values=status_data.values, names=status_data.index,
                     color=status_data.index, color_discrete_map=colors)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Tasks by Type")
        type_data = tasks_df["task_type"].value_counts()
        fig = px.bar(x=type_data.index, y=type_data.values, color_discrete_sequence=['#4A90A4'])
        fig.update_layout(height=350, xaxis_title="", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Workload by Team Member")
        assignee_data = tasks_df[tasks_df["status"] != "Completed"].groupby("assigned_to").size().sort_values(ascending=True)
        fig = px.bar(x=assignee_data.values, y=assignee_data.index, orientation='h', color_discrete_sequence=['#1E3A5F'])
        fig.update_layout(height=350, xaxis_title="Open Tasks", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Priority Distribution")
        priority_data = tasks_df["priority"].value_counts()
        colors = {"High": "#DC3545", "Medium": "#FFC107", "Low": "#28A745"}
        fig = px.pie(values=priority_data.values, names=priority_data.index,
                     color=priority_data.index, color_discrete_map=colors, hole=0.4)
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Workflow Templates")
    
    workflows = [
        {"name": "New Business Submission", "steps": 8, "avg_time": "3 days", "status": "Active", "uses": 156},
        {"name": "Policy Renewal", "steps": 6, "avg_time": "2 days", "status": "Active", "uses": 423},
        {"name": "Claims Processing", "steps": 10, "avg_time": "5 days", "status": "Active", "uses": 89},
        {"name": "Customer Onboarding", "steps": 5, "avg_time": "1 day", "status": "Active", "uses": 234},
        {"name": "Quote Follow-up", "steps": 4, "avg_time": "4 hours", "status": "Active", "uses": 567},
        {"name": "Certificate Request", "steps": 3, "avg_time": "1 hour", "status": "Draft", "uses": 0},
    ]
    
    workflow_df = pd.DataFrame(workflows)
    
    st.dataframe(
        workflow_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "name": st.column_config.TextColumn("Workflow Name", width="large"),
            "steps": st.column_config.NumberColumn("Steps", width="small"),
            "avg_time": st.column_config.TextColumn("Avg Completion", width="small"),
            "status": st.column_config.TextColumn("Status", width="small"),
            "uses": st.column_config.NumberColumn("Times Used", width="small"),
        }
    )
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Create New Workflow")
        workflow_name = st.text_input("Workflow Name")
        trigger = st.selectbox("Trigger", ["Manual", "New Policy", "Policy Expiration", "New Customer", "Quote Created"])
        
        st.markdown("**Workflow Steps:**")
        step1 = st.text_input("Step 1", placeholder="e.g., Send welcome email")
        step2 = st.text_input("Step 2", placeholder="e.g., Assign account manager")
        step3 = st.text_input("Step 3", placeholder="e.g., Schedule follow-up call")
        
        if st.button("Create Workflow"):
            st.success(f"Workflow '{workflow_name}' created!")
    
    with col2:
        st.subheader("Automation Rules")
        st.info("🤖 Set up automated triggers and actions")
        
        with st.expander("Rule: Auto-assign renewals"):
            st.write("**Trigger:** Policy expiring in 60 days")
            st.write("**Action:** Create renewal task, assign to account manager")
            st.write("**Status:** ✅ Active")
        
        with st.expander("Rule: Quote follow-up"):
            st.write("**Trigger:** Quote created, no response in 3 days")
            st.write("**Action:** Create follow-up task, send reminder email")
            st.write("**Status:** ✅ Active")
        
        with st.expander("Rule: Certificate auto-generation"):
            st.write("**Trigger:** Certificate request received")
            st.write("**Action:** Generate certificate, send to requester")
            st.write("**Status:** ⚠️ Draft")

with tab4:
    st.subheader("Create New Task")
    
    with st.form("new_task_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Task Title")
            task_type = st.selectbox("Task Type", ["Follow-up", "Renewal Review", "Quote Request", 
                                                    "Claims Support", "Policy Change", "Document Request"])
            priority = st.selectbox("Priority", ["High", "Medium", "Low"])
            description = st.text_area("Description")
        
        with col2:
            assigned_to = st.selectbox("Assign To", options=data["employees"]["name"].tolist())
            due_date = st.date_input("Due Date", datetime.now() + timedelta(days=7))
            related_customer = st.selectbox("Related Customer", options=["None"] + data["customers"]["name"].tolist())
            related_policy = st.selectbox("Related Policy", options=["None"] + data["policies"]["policy_id"].tolist())
        
        submitted = st.form_submit_button("Create Task", use_container_width=True)
        if submitted:
            st.success(f"✅ Task '{title}' created and assigned to {assigned_to}!")

# Sidebar
with st.sidebar:
    st.markdown("### My Tasks")
    my_tasks = tasks_df[tasks_df["assigned_to"] == "Sarah Johnson"]
    st.metric("Open", len(my_tasks[my_tasks["status"] == "Open"]))
    st.metric("In Progress", len(my_tasks[my_tasks["status"] == "In Progress"]))
    
    st.markdown("---")
    st.markdown("### Due Today")
    today = datetime.now().date()
    due_today = tasks_df[pd.to_datetime(tasks_df["due_date"]).dt.date == today]
    for _, task in due_today.head(3).iterrows():
        st.write(f"• {task['title'][:30]}...")

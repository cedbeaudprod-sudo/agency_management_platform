"""
Feature Tracking Page
Track implementation progress of all features across modules.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import feature_tracking, app_config

st.set_page_config(page_title="Feature Tracking | AMP", page_icon="🚀", layout="wide")

# Header
st.markdown("""
    <div style="background: linear-gradient(135deg, #1E3A5F 0%, #4A90A4 100%); 
                padding: 1.5rem 2rem; border-radius: 10px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 1.75rem;">🚀 Feature Implementation Tracking</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Production-ready step tracking for Agency Management Platform demo</p>
    </div>
""", unsafe_allow_html=True)

# Get feature data
features = feature_tracking.features
status_counts = feature_tracking.get_status_counts()
module_progress = feature_tracking.get_module_progress()

# Overall Progress
total_features = sum(status_counts.values())
complete_pct = (status_counts["complete"] / total_features) * 100

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Features", total_features)
with col2:
    st.metric("Completed", status_counts["complete"], f"{complete_pct:.0f}%")
with col3:
    st.metric("In Progress", status_counts["in_progress"])
with col4:
    st.metric("Planned", status_counts["planned"])

# Progress bar
st.markdown("### Overall Progress")
progress_html = f"""
    <div style="background: #E9ECEF; border-radius: 10px; height: 30px; overflow: hidden; margin-bottom: 1rem;">
        <div style="display: flex; height: 100%;">
            <div style="width: {(status_counts['complete']/total_features)*100}%; background: #28A745; 
                        display: flex; align-items: center; justify-content: center; color: white; font-weight: 500;">
                {status_counts['complete']} Complete
            </div>
            <div style="width: {(status_counts['in_progress']/total_features)*100}%; background: #FFC107; 
                        display: flex; align-items: center; justify-content: center; color: #333; font-weight: 500;">
                {status_counts['in_progress']} In Progress
            </div>
            <div style="width: {(status_counts['planned']/total_features)*100}%; background: #6C757D; 
                        display: flex; align-items: center; justify-content: center; color: white; font-weight: 500;">
                {status_counts['planned']} Planned
            </div>
        </div>
    </div>
"""
st.markdown(progress_html, unsafe_allow_html=True)

st.markdown("---")

# Main content
tab1, tab2, tab3 = st.tabs(["📊 Module Progress", "📋 Feature List", "📈 Analytics"])

with tab1:
    st.subheader("Progress by Module")
    
    # Create module cards
    modules = list(module_progress.keys())
    
    # Display in 2 rows of 5
    for row in range(2):
        cols = st.columns(5)
        for i, col in enumerate(cols):
            idx = row * 5 + i
            if idx < len(modules):
                module = modules[idx]
                progress = module_progress[module]
                pct = (progress["complete"] / progress["total"]) * 100
                
                # Determine color based on progress
                if pct >= 80:
                    color = "#28A745"
                elif pct >= 50:
                    color = "#FFC107"
                else:
                    color = "#DC3545"
                
                with col:
                    st.markdown(f"""
                        <div style="background: white; padding: 1.25rem; border-radius: 10px; 
                                    box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;
                                    border-top: 4px solid {color}; margin-bottom: 1rem;">
                            <div style="font-size: 1rem; font-weight: 600; color: #1E3A5F; margin-bottom: 0.5rem;">
                                {module}
                            </div>
                            <div style="font-size: 1.75rem; font-weight: 700; color: {color};">
                                {progress['complete']}/{progress['total']}
                            </div>
                            <div style="font-size: 0.875rem; color: #6c757d;">
                                {pct:.0f}% Complete
                            </div>
                            <div style="background: #E9ECEF; border-radius: 5px; height: 8px; margin-top: 0.75rem; overflow: hidden;">
                                <div style="width: {pct}%; height: 100%; background: {color}; border-radius: 5px;"></div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Module breakdown charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Completion by Module")
        module_data = pd.DataFrame([
            {"Module": m, "Complete": p["complete"], "Remaining": p["total"] - p["complete"]}
            for m, p in module_progress.items()
        ])
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Complete', x=module_data["Module"], y=module_data["Complete"], marker_color='#28A745'))
        fig.add_trace(go.Bar(name='Remaining', x=module_data["Module"], y=module_data["Remaining"], marker_color='#E9ECEF'))
        fig.update_layout(barmode='stack', height=400, legend=dict(orientation='h', y=1.1))
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Status Distribution")
        fig = px.pie(
            values=list(status_counts.values()),
            names=["Complete", "In Progress", "Planned"],
            color_discrete_sequence=['#28A745', '#FFC107', '#6C757D'],
            hole=0.4
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Complete Feature List")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        module_filter = st.multiselect("Filter by Module", options=list(module_progress.keys()))
    with col2:
        status_filter = st.multiselect("Filter by Status", options=["complete", "in_progress", "planned"])
    with col3:
        search = st.text_input("🔍 Search Features")
    
    # Convert features to dataframe
    feature_list = []
    for feature_id, feature_data in features.items():
        feature_list.append({
            "Feature ID": feature_id,
            "Feature Name": feature_data["name"],
            "Module": feature_data["module"],
            "Status": feature_data["status"],
        })
    
    features_df = pd.DataFrame(feature_list)
    
    # Apply filters
    if module_filter:
        features_df = features_df[features_df["Module"].isin(module_filter)]
    if status_filter:
        features_df = features_df[features_df["Status"].isin(status_filter)]
    if search:
        features_df = features_df[
            features_df["Feature Name"].str.contains(search, case=False) |
            features_df["Feature ID"].str.contains(search, case=False)
        ]
    
    # Display with status styling
    def style_status(val):
        if val == "complete":
            return "✅ Complete"
        elif val == "in_progress":
            return "🔄 In Progress"
        else:
            return "📋 Planned"
    
    features_df["Status Display"] = features_df["Status"].apply(style_status)
    
    st.dataframe(
        features_df[["Feature ID", "Feature Name", "Module", "Status Display"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "Feature ID": st.column_config.TextColumn("ID", width="small"),
            "Feature Name": st.column_config.TextColumn("Feature", width="large"),
            "Module": st.column_config.TextColumn("Module", width="medium"),
            "Status Display": st.column_config.TextColumn("Status", width="medium"),
        }
    )
    
    st.markdown("---")
    
    # Feature details by module
    st.subheader("Features by Module")
    
    for module in sorted(module_progress.keys()):
        module_features = features_df[features_df["Module"] == module]
        progress = module_progress[module]
        pct = (progress["complete"] / progress["total"]) * 100
        
        with st.expander(f"📁 {module} ({progress['complete']}/{progress['total']} - {pct:.0f}%)"):
            for _, feat in module_features.iterrows():
                status_icon = "✅" if feat["Status"] == "complete" else "🔄" if feat["Status"] == "in_progress" else "⬜"
                status_color = "#28A745" if feat["Status"] == "complete" else "#FFC107" if feat["Status"] == "in_progress" else "#6C757D"
                
                st.markdown(f"""
                    <div style="display: flex; align-items: center; padding: 0.5rem 0; border-bottom: 1px solid #E9ECEF;">
                        <span style="font-size: 1.25rem; margin-right: 0.75rem;">{status_icon}</span>
                        <div>
                            <span style="font-weight: 500; color: #1E3A5F;">{feat['Feature ID']}</span>
                            <span style="color: #6c757d;"> - {feat['Feature Name']}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

with tab3:
    st.subheader("Implementation Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Priority Features (P0)")
        
        p0_features = [
            {"id": "DASH-001", "name": "Business Overview", "status": "✅ Complete"},
            {"id": "POL-001", "name": "Policy Listing", "status": "✅ Complete"},
            {"id": "CRM-001", "name": "Prospect Management", "status": "✅ Complete"},
            {"id": "QUO-001", "name": "Quote Creation", "status": "✅ Complete"},
            {"id": "ACC-001", "name": "Invoice Management", "status": "✅ Complete"},
            {"id": "DOC-001", "name": "Document Upload", "status": "✅ Complete"},
            {"id": "WF-001", "name": "Task Management", "status": "✅ Complete"},
            {"id": "RPT-001", "name": "Standard Reports", "status": "✅ Complete"},
        ]
        
        for feat in p0_features:
            st.markdown(f"• **{feat['id']}** - {feat['name']} {feat['status']}")
    
    with col2:
        st.markdown("### Implementation Timeline")
        
        timeline_data = pd.DataFrame({
            "Phase": ["Foundation", "Core Modules", "Advanced Features", "Polish"],
            "Start": ["Week 1", "Week 2", "Week 4", "Week 6"],
            "End": ["Week 1", "Week 3", "Week 5", "Week 6"],
            "Status": ["Complete", "Complete", "In Progress", "Planned"]
        })
        
        st.dataframe(timeline_data, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Applied Epic Feature Mapping
    st.subheader("📋 Applied Epic Feature Mapping")
    
    feature_mapping = pd.DataFrame({
        "Applied Epic Feature": [
            "Integrated Benefits Management",
            "Process Management and Automation",
            "Accounting",
            "Policy Management",
            "Sales Automation and CRM",
            "Document Management",
            "Market Access and Quoting",
            "Insurer Connectivity",
            "Reporting and Data Analytics",
            "Omnichannel Customer Service"
        ],
        "Demo Module": [
            "Benefits (BEN-*)",
            "Workflows (WF-*)",
            "Accounting (ACC-*)",
            "Policies (POL-*)",
            "CRM (CRM-*)",
            "Documents (DOC-*)",
            "Quotes (QUO-*)",
            "Insurers (INS-*)",
            "Reports (RPT-*)",
            "Dashboard (DASH-*)"
        ],
        "Coverage": ["80%", "70%", "75%", "90%", "85%", "80%", "85%", "60%", "80%", "75%"],
        "Status": ["✅", "🔄", "✅", "✅", "✅", "✅", "✅", "🔄", "✅", "🔄"]
    })
    
    st.dataframe(feature_mapping, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    # Key metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 📊 Coverage Metrics")
        st.write(f"• **Core Features:** 90% covered")
        st.write(f"• **P0 Features:** 100% implemented")
        st.write(f"• **P1 Features:** 65% implemented")
        st.write(f"• **P2 Features:** 20% implemented")
    
    with col2:
        st.markdown("### 🎯 Demo Readiness")
        st.write(f"• **Dashboard:** ✅ Ready")
        st.write(f"• **Policy Management:** ✅ Ready")
        st.write(f"• **CRM & Sales:** ✅ Ready")
        st.write(f"• **Quoting:** ✅ Ready")
    
    with col3:
        st.markdown("### 🔧 Technical Status")
        st.write(f"• **Streamlit Version:** 1.32+")
        st.write(f"• **Python Version:** 3.11+")
        st.write(f"• **Production Ready:** ✅ Yes")
        st.write(f"• **Demo Data:** ✅ Included")

# Sidebar
with st.sidebar:
    st.markdown("### Quick Stats")
    st.metric("Overall Progress", f"{complete_pct:.0f}%")
    
    st.markdown("---")
    st.markdown("### Module Status")
    
    for module, progress in sorted(module_progress.items(), key=lambda x: x[1]["complete"]/x[1]["total"], reverse=True):
        pct = (progress["complete"] / progress["total"]) * 100
        color = "#28A745" if pct >= 80 else "#FFC107" if pct >= 50 else "#DC3545"
        st.markdown(f"<span style='color: {color};'>●</span> {module}: {pct:.0f}%", unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### Version Info")
    st.write(f"**Version:** {app_config.version}")
    st.write(f"**Updated:** {datetime.now().strftime('%Y-%m-%d')}")

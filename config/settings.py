"""
Configuration settings for Agency Management Platform.
Production-ready configuration with environment variable support.
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    driver: str = "sqlite"
    host: str = "localhost"
    port: int = 5432
    name: str = "agency_db"
    user: str = ""
    password: str = ""
    
    @property
    def url(self) -> str:
        if self.driver == "sqlite":
            return f"sqlite:///{BASE_DIR / 'data' / 'agency.db'}"
        return f"{self.driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


@dataclass
class AppConfig:
    """Application configuration settings."""
    name: str = "Agency Management Platform"
    version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    
    # UI Settings
    page_icon: str = "🏢"
    layout: str = "wide"
    theme_primary_color: str = "#1E3A5F"
    theme_secondary_color: str = "#4A90A4"
    theme_accent_color: str = "#28A745"
    
    # Feature Flags
    enable_benefits: bool = True
    enable_accounting: bool = True
    enable_documents: bool = True
    enable_workflows: bool = True


@dataclass
class FeatureTracking:
    """Feature implementation tracking."""
    features: dict = field(default_factory=lambda: {
        # Dashboard Module
        "DASH-001": {"name": "Business Overview", "status": "complete", "module": "Dashboard"},
        "DASH-002": {"name": "KPI Widgets", "status": "complete", "module": "Dashboard"},
        "DASH-003": {"name": "Graphical Insights", "status": "complete", "module": "Dashboard"},
        "DASH-004": {"name": "Employee Productivity", "status": "in_progress", "module": "Dashboard"},
        "DASH-005": {"name": "Profitability Analysis", "status": "planned", "module": "Dashboard"},
        
        # Policy Module
        "POL-001": {"name": "Policy Listing", "status": "complete", "module": "Policies"},
        "POL-002": {"name": "Policy Details", "status": "complete", "module": "Policies"},
        "POL-003": {"name": "Lifecycle Tracking", "status": "complete", "module": "Policies"},
        "POL-004": {"name": "P&C Policies", "status": "in_progress", "module": "Policies"},
        "POL-005": {"name": "Back-Office Admin", "status": "planned", "module": "Policies"},
        
        # Benefits Module
        "BEN-001": {"name": "Plan Information", "status": "complete", "module": "Benefits"},
        "BEN-002": {"name": "Eligibility Criteria", "status": "in_progress", "module": "Benefits"},
        "BEN-003": {"name": "Stop Loss & TPA", "status": "planned", "module": "Benefits"},
        "BEN-004": {"name": "Commission Tracking", "status": "planned", "module": "Benefits"},
        "BEN-005": {"name": "Plan Summaries", "status": "planned", "module": "Benefits"},
        
        # CRM Module
        "CRM-001": {"name": "Prospect Management", "status": "complete", "module": "CRM"},
        "CRM-002": {"name": "Pipeline View", "status": "complete", "module": "CRM"},
        "CRM-003": {"name": "Renewal Tracking", "status": "complete", "module": "CRM"},
        "CRM-004": {"name": "Customer 360 View", "status": "in_progress", "module": "CRM"},
        "CRM-005": {"name": "Activity Logging", "status": "planned", "module": "CRM"},
        
        # Quoting Module
        "QUO-001": {"name": "Quote Creation", "status": "complete", "module": "Quotes"},
        "QUO-002": {"name": "Personal Lines", "status": "complete", "module": "Quotes"},
        "QUO-003": {"name": "Commercial Lines", "status": "complete", "module": "Quotes"},
        "QUO-004": {"name": "Multi-Carrier Quotes", "status": "in_progress", "module": "Quotes"},
        "QUO-005": {"name": "Quick Quote", "status": "planned", "module": "Quotes"},
        
        # Accounting Module
        "ACC-001": {"name": "Invoice Management", "status": "complete", "module": "Accounting"},
        "ACC-002": {"name": "Commission Tracking", "status": "complete", "module": "Accounting"},
        "ACC-003": {"name": "Payment Processing", "status": "in_progress", "module": "Accounting"},
        "ACC-004": {"name": "Financial Reports", "status": "planned", "module": "Accounting"},
        "ACC-005": {"name": "FP&A Dashboard", "status": "planned", "module": "Accounting"},
        
        # Document Module
        "DOC-001": {"name": "Document Upload", "status": "complete", "module": "Documents"},
        "DOC-002": {"name": "Folder Organization", "status": "complete", "module": "Documents"},
        "DOC-003": {"name": "Document Search", "status": "in_progress", "module": "Documents"},
        "DOC-004": {"name": "Version Control", "status": "planned", "module": "Documents"},
        "DOC-005": {"name": "History Tracking", "status": "planned", "module": "Documents"},
        
        # Workflow Module
        "WF-001": {"name": "Task Management", "status": "complete", "module": "Workflows"},
        "WF-002": {"name": "Workflow Templates", "status": "in_progress", "module": "Workflows"},
        "WF-003": {"name": "Automated Triggers", "status": "planned", "module": "Workflows"},
        "WF-004": {"name": "Task Reassignment", "status": "planned", "module": "Workflows"},
        "WF-005": {"name": "Process Monitoring", "status": "planned", "module": "Workflows"},
        
        # Insurer Module
        "INS-001": {"name": "Carrier Directory", "status": "complete", "module": "Insurers"},
        "INS-002": {"name": "Download Integration", "status": "planned", "module": "Insurers"},
        "INS-003": {"name": "Real-time Sync", "status": "planned", "module": "Insurers"},
        
        # Reporting Module
        "RPT-001": {"name": "Standard Reports", "status": "complete", "module": "Reports"},
        "RPT-002": {"name": "Custom Reports", "status": "in_progress", "module": "Reports"},
        "RPT-003": {"name": "Export Functions", "status": "complete", "module": "Reports"},
        "RPT-004": {"name": "Scheduled Reports", "status": "planned", "module": "Reports"},
    })
    
    def get_status_counts(self) -> dict:
        """Get count of features by status."""
        counts = {"complete": 0, "in_progress": 0, "planned": 0}
        for feature in self.features.values():
            counts[feature["status"]] += 1
        return counts
    
    def get_module_progress(self) -> dict:
        """Get progress by module."""
        modules = {}
        for feature in self.features.values():
            module = feature["module"]
            if module not in modules:
                modules[module] = {"complete": 0, "total": 0}
            modules[module]["total"] += 1
            if feature["status"] == "complete":
                modules[module]["complete"] += 1
        return modules


# Global instances
db_config = DatabaseConfig()
app_config = AppConfig()
feature_tracking = FeatureTracking()

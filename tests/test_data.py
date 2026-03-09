"""
Tests for data generation module.
"""

import pytest
import pandas as pd
from datetime import datetime

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.sample_data import (
    generate_customers,
    generate_policies,
    generate_quotes,
    generate_crm_opportunities,
    generate_benefits_plans,
    generate_invoices,
    generate_tasks,
    generate_commissions,
    generate_kpi_data,
    get_monthly_revenue,
    get_all_sample_data,
)


class TestDataGeneration:
    """Test cases for sample data generation."""

    def test_generate_customers(self):
        """Test customer data generation."""
        customers = generate_customers(50)
        
        assert isinstance(customers, pd.DataFrame)
        assert len(customers) == 50
        assert "customer_id" in customers.columns
        assert "name" in customers.columns
        assert "type" in customers.columns
        assert customers["type"].isin(["Commercial", "Personal"]).all()

    def test_generate_policies(self):
        """Test policy data generation."""
        customers = generate_customers(20)
        policies = generate_policies(customers, 100)
        
        assert isinstance(policies, pd.DataFrame)
        assert len(policies) == 100
        assert "policy_id" in policies.columns
        assert "customer_id" in policies.columns
        assert "premium" in policies.columns
        assert (policies["premium"] > 0).all()

    def test_generate_quotes(self):
        """Test quote data generation."""
        customers = generate_customers(20)
        quotes = generate_quotes(customers, 50)
        
        assert isinstance(quotes, pd.DataFrame)
        assert len(quotes) == 50
        assert "quote_id" in quotes.columns
        assert "quoted_premium" in quotes.columns

    def test_generate_crm_opportunities(self):
        """Test CRM opportunity generation."""
        customers = generate_customers(20)
        opportunities = generate_crm_opportunities(customers, 30)
        
        assert isinstance(opportunities, pd.DataFrame)
        assert len(opportunities) == 30
        assert "opportunity_id" in opportunities.columns
        assert "stage" in opportunities.columns
        assert "probability" in opportunities.columns

    def test_generate_benefits_plans(self):
        """Test benefits plan generation."""
        plans = generate_benefits_plans(25)
        
        assert isinstance(plans, pd.DataFrame)
        assert len(plans) == 25
        assert "plan_id" in plans.columns
        assert "benefit_type" in plans.columns
        assert "monthly_premium" in plans.columns

    def test_generate_tasks(self):
        """Test task generation."""
        tasks = generate_tasks(20)
        
        assert isinstance(tasks, pd.DataFrame)
        assert len(tasks) == 20
        assert "task_id" in tasks.columns
        assert "priority" in tasks.columns
        assert "status" in tasks.columns

    def test_generate_kpi_data(self):
        """Test KPI data generation."""
        kpis = generate_kpi_data()
        
        assert isinstance(kpis, dict)
        assert "total_premium" in kpis
        assert "active_policies" in kpis
        assert "retention_rate" in kpis
        assert kpis["total_premium"] > 0

    def test_get_monthly_revenue(self):
        """Test monthly revenue generation."""
        revenue = get_monthly_revenue()
        
        assert isinstance(revenue, pd.DataFrame)
        assert "month" in revenue.columns
        assert "total_revenue" in revenue.columns
        assert "new_business" in revenue.columns
        assert "renewals" in revenue.columns

    def test_get_all_sample_data(self):
        """Test complete data set generation."""
        data = get_all_sample_data()
        
        assert isinstance(data, dict)
        expected_keys = [
            "customers", "policies", "quotes", "opportunities",
            "benefits", "invoices", "tasks", "commissions",
            "monthly_revenue", "kpis", "employees", "carriers"
        ]
        
        for key in expected_keys:
            assert key in data, f"Missing key: {key}"


class TestDataIntegrity:
    """Test data integrity and relationships."""

    def test_policy_customer_relationship(self):
        """Test that all policies reference valid customers."""
        data = get_all_sample_data()
        
        customer_ids = set(data["customers"]["customer_id"])
        policy_customer_ids = set(data["policies"]["customer_id"])
        
        assert policy_customer_ids.issubset(customer_ids)

    def test_commission_policy_relationship(self):
        """Test that commissions reference valid policies."""
        data = get_all_sample_data()
        
        policy_ids = set(data["policies"]["policy_id"])
        commission_policy_ids = set(data["commissions"]["policy_id"])
        
        assert commission_policy_ids.issubset(policy_ids)

    def test_date_validity(self):
        """Test that dates are valid and in expected ranges."""
        data = get_all_sample_data()
        
        # Policy dates
        policies = data["policies"]
        assert (pd.to_datetime(policies["effective_date"]) <= pd.to_datetime(policies["expiration_date"])).all()


class TestConfigSettings:
    """Test configuration settings."""

    def test_feature_tracking_counts(self):
        """Test feature tracking statistics."""
        from config.settings import feature_tracking
        
        status_counts = feature_tracking.get_status_counts()
        
        assert "complete" in status_counts
        assert "in_progress" in status_counts
        assert "planned" in status_counts
        assert sum(status_counts.values()) > 0

    def test_module_progress(self):
        """Test module progress calculation."""
        from config.settings import feature_tracking
        
        module_progress = feature_tracking.get_module_progress()
        
        assert len(module_progress) > 0
        
        for module, progress in module_progress.items():
            assert "complete" in progress
            assert "total" in progress
            assert progress["complete"] <= progress["total"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

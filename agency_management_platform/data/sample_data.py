"""
Sample Data Generator for Agency Management Platform.
Generates realistic demo data for all modules.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
import pandas as pd
from dataclasses import dataclass

# Seed for reproducibility
random.seed(42)


# ==================== CONSTANTS ====================

CARRIERS = [
    "Travelers", "Liberty Mutual", "Hartford", "Chubb", "AIG",
    "Zurich", "CNA", "Nationwide", "Progressive", "State Farm",
    "Allstate", "USAA", "Farmers", "American Family", "Erie Insurance"
]

POLICY_TYPES = {
    "personal": ["Auto", "Homeowners", "Renters", "Umbrella", "Life", "Motorcycle", "Boat"],
    "commercial": ["General Liability", "Professional Liability", "Workers Comp", 
                   "Commercial Auto", "Property", "Cyber Liability", "D&O", "E&O"]
}

POLICY_STATUS = ["Active", "Pending", "Expired", "Cancelled", "In Renewal"]

LEAD_SOURCES = ["Website", "Referral", "Cold Call", "Trade Show", "Social Media", "Partner", "Walk-in"]

CRM_STAGES = ["Lead", "Contacted", "Qualified", "Proposal", "Negotiation", "Won", "Lost"]

BENEFIT_TYPES = ["Medical", "Dental", "Vision", "Life", "Disability", "401k", "HSA", "FSA"]

TASK_TYPES = ["Follow-up", "Renewal Review", "Quote Request", "Claims Support", 
              "Policy Change", "Document Request", "Onboarding", "Annual Review"]

EMPLOYEES = [
    {"id": 1, "name": "Sarah Johnson", "role": "Account Manager", "team": "Commercial"},
    {"id": 2, "name": "Michael Chen", "role": "Producer", "team": "Personal"},
    {"id": 3, "name": "Emily Rodriguez", "role": "CSR", "team": "Service"},
    {"id": 4, "name": "James Wilson", "role": "Account Manager", "team": "Benefits"},
    {"id": 5, "name": "Amanda Foster", "role": "Producer", "team": "Commercial"},
    {"id": 6, "name": "David Kim", "role": "CSR", "team": "Service"},
    {"id": 7, "name": "Lisa Thompson", "role": "Account Manager", "team": "Personal"},
    {"id": 8, "name": "Robert Martinez", "role": "Producer", "team": "Benefits"},
]


# ==================== DATA GENERATORS ====================

def generate_customers(n: int = 100) -> pd.DataFrame:
    """Generate sample customer data."""
    first_names = ["John", "Jane", "Michael", "Sarah", "David", "Emily", "James", "Amanda", 
                   "Robert", "Lisa", "William", "Jennifer", "Richard", "Elizabeth", "Thomas"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", 
                  "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson"]
    company_types = ["LLC", "Inc", "Corp", "Co", "Industries", "Solutions", "Group", "Partners"]
    
    customers = []
    for i in range(1, n + 1):
        is_commercial = random.random() > 0.4
        if is_commercial:
            name = f"{random.choice(last_names)} {random.choice(company_types)}"
            customer_type = "Commercial"
        else:
            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            customer_type = "Personal"
        
        customers.append({
            "customer_id": f"CUS-{i:05d}",
            "name": name,
            "type": customer_type,
            "email": f"{name.lower().replace(' ', '.')}@email.com",
            "phone": f"({random.randint(200,999)}) {random.randint(200,999)}-{random.randint(1000,9999)}",
            "city": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", 
                                   "Philadelphia", "San Antonio", "San Diego", "Dallas", "Austin"]),
            "state": random.choice(["NY", "CA", "TX", "FL", "IL", "PA", "AZ", "OH", "GA", "NC"]),
            "created_date": datetime.now() - timedelta(days=random.randint(30, 1000)),
            "account_manager": random.choice(EMPLOYEES)["name"],
            "total_premium": round(random.uniform(5000, 500000), 2),
            "policies_count": random.randint(1, 8),
            "status": random.choice(["Active", "Prospect", "Former"]),
        })
    
    return pd.DataFrame(customers)


def generate_policies(customers_df: pd.DataFrame, n: int = 200) -> pd.DataFrame:
    """Generate sample policy data."""
    policies = []
    
    for i in range(1, n + 1):
        customer = customers_df.sample(1).iloc[0]
        is_commercial = customer["type"] == "Commercial"
        policy_type_category = "commercial" if is_commercial else "personal"
        policy_type = random.choice(POLICY_TYPES[policy_type_category])
        
        effective_date = datetime.now() - timedelta(days=random.randint(-30, 365))
        expiration_date = effective_date + timedelta(days=365)
        
        premium = round(random.uniform(1000, 100000) if is_commercial else random.uniform(500, 15000), 2)
        
        policies.append({
            "policy_id": f"POL-{i:06d}",
            "customer_id": customer["customer_id"],
            "customer_name": customer["name"],
            "policy_type": policy_type,
            "line_of_business": policy_type_category.title(),
            "carrier": random.choice(CARRIERS),
            "premium": premium,
            "effective_date": effective_date,
            "expiration_date": expiration_date,
            "status": random.choice(POLICY_STATUS),
            "commission_rate": round(random.uniform(0.08, 0.15), 3),
            "account_manager": customer["account_manager"],
            "last_modified": datetime.now() - timedelta(days=random.randint(0, 60)),
        })
    
    return pd.DataFrame(policies)


def generate_quotes(customers_df: pd.DataFrame, n: int = 75) -> pd.DataFrame:
    """Generate sample quote data."""
    quotes = []
    
    for i in range(1, n + 1):
        customer = customers_df.sample(1).iloc[0]
        is_commercial = customer["type"] == "Commercial"
        policy_type_category = "commercial" if is_commercial else "personal"
        policy_type = random.choice(POLICY_TYPES[policy_type_category])
        
        created_date = datetime.now() - timedelta(days=random.randint(0, 90))
        
        quotes.append({
            "quote_id": f"QUO-{i:06d}",
            "customer_id": customer["customer_id"],
            "customer_name": customer["name"],
            "policy_type": policy_type,
            "line_of_business": policy_type_category.title(),
            "carrier": random.choice(CARRIERS),
            "quoted_premium": round(random.uniform(1000, 50000), 2),
            "created_date": created_date,
            "expiry_date": created_date + timedelta(days=30),
            "status": random.choice(["Draft", "Submitted", "Accepted", "Declined", "Expired"]),
            "producer": random.choice([e["name"] for e in EMPLOYEES if e["role"] == "Producer"]),
        })
    
    return pd.DataFrame(quotes)


def generate_crm_opportunities(customers_df: pd.DataFrame, n: int = 50) -> pd.DataFrame:
    """Generate CRM pipeline opportunities."""
    opportunities = []
    
    for i in range(1, n + 1):
        customer = customers_df.sample(1).iloc[0]
        created_date = datetime.now() - timedelta(days=random.randint(0, 180))
        stage = random.choice(CRM_STAGES)
        
        opportunities.append({
            "opportunity_id": f"OPP-{i:05d}",
            "customer_id": customer["customer_id"],
            "customer_name": customer["name"],
            "opportunity_name": f"{customer['name']} - {random.choice(['New Business', 'Cross-sell', 'Renewal', 'Upsell'])}",
            "stage": stage,
            "probability": {"Lead": 10, "Contacted": 20, "Qualified": 40, "Proposal": 60, 
                           "Negotiation": 80, "Won": 100, "Lost": 0}[stage],
            "expected_premium": round(random.uniform(5000, 200000), 2),
            "expected_commission": round(random.uniform(500, 20000), 2),
            "source": random.choice(LEAD_SOURCES),
            "producer": random.choice([e["name"] for e in EMPLOYEES if e["role"] == "Producer"]),
            "created_date": created_date,
            "expected_close_date": created_date + timedelta(days=random.randint(14, 90)),
            "last_activity": datetime.now() - timedelta(days=random.randint(0, 30)),
        })
    
    return pd.DataFrame(opportunities)


def generate_benefits_plans(n: int = 30) -> pd.DataFrame:
    """Generate sample benefits plans data."""
    plans = []
    
    for i in range(1, n + 1):
        benefit_type = random.choice(BENEFIT_TYPES)
        
        plans.append({
            "plan_id": f"BEN-{i:05d}",
            "plan_name": f"{random.choice(['Premium', 'Standard', 'Basic', 'Elite', 'Essential'])} {benefit_type} Plan",
            "benefit_type": benefit_type,
            "carrier": random.choice(["BlueCross", "Aetna", "Cigna", "United Healthcare", "Humana", "Kaiser"]),
            "employer_contribution": round(random.uniform(50, 100), 1),
            "employee_contribution": round(random.uniform(0, 50), 1),
            "monthly_premium": round(random.uniform(200, 1500), 2),
            "deductible": random.choice([500, 1000, 1500, 2000, 2500, 3000]),
            "coverage_level": random.choice(["Individual", "Individual + Spouse", "Family"]),
            "effective_date": datetime.now() - timedelta(days=random.randint(0, 365)),
            "renewal_date": datetime.now() + timedelta(days=random.randint(30, 365)),
            "enrolled_count": random.randint(10, 500),
            "status": random.choice(["Active", "Pending Renewal", "Expired"]),
        })
    
    return pd.DataFrame(plans)


def generate_invoices(policies_df: pd.DataFrame, n: int = 100) -> pd.DataFrame:
    """Generate sample invoice data."""
    invoices = []
    
    for i in range(1, n + 1):
        policy = policies_df.sample(1).iloc[0]
        invoice_date = datetime.now() - timedelta(days=random.randint(0, 180))
        due_date = invoice_date + timedelta(days=30)
        
        invoices.append({
            "invoice_id": f"INV-{i:06d}",
            "policy_id": policy["policy_id"],
            "customer_name": policy["customer_name"],
            "amount": round(policy["premium"] / 12, 2),  # Monthly premium
            "invoice_date": invoice_date,
            "due_date": due_date,
            "status": random.choice(["Paid", "Pending", "Overdue", "Cancelled"]),
            "payment_date": invoice_date + timedelta(days=random.randint(1, 45)) if random.random() > 0.3 else None,
            "payment_method": random.choice(["ACH", "Check", "Credit Card", "Wire", None]),
        })
    
    return pd.DataFrame(invoices)


def generate_tasks(n: int = 40) -> pd.DataFrame:
    """Generate sample tasks/workflow items."""
    tasks = []
    
    for i in range(1, n + 1):
        created_date = datetime.now() - timedelta(days=random.randint(0, 30))
        due_date = created_date + timedelta(days=random.randint(1, 14))
        
        tasks.append({
            "task_id": f"TSK-{i:05d}",
            "title": f"{random.choice(TASK_TYPES)} - {random.choice(['Client', 'Policy', 'Renewal', 'Claim'])} #{random.randint(1000, 9999)}",
            "task_type": random.choice(TASK_TYPES),
            "priority": random.choice(["High", "Medium", "Low"]),
            "status": random.choice(["Open", "In Progress", "Completed", "On Hold"]),
            "assigned_to": random.choice(EMPLOYEES)["name"],
            "created_by": random.choice(EMPLOYEES)["name"],
            "created_date": created_date,
            "due_date": due_date,
            "completed_date": due_date - timedelta(days=random.randint(0, 3)) if random.random() > 0.4 else None,
        })
    
    return pd.DataFrame(tasks)


def generate_commissions(policies_df: pd.DataFrame) -> pd.DataFrame:
    """Generate commission data from policies."""
    commissions = []
    
    for _, policy in policies_df.iterrows():
        commission_amount = round(policy["premium"] * policy["commission_rate"], 2)
        
        commissions.append({
            "commission_id": f"COM-{len(commissions)+1:06d}",
            "policy_id": policy["policy_id"],
            "customer_name": policy["customer_name"],
            "carrier": policy["carrier"],
            "premium": policy["premium"],
            "commission_rate": policy["commission_rate"],
            "commission_amount": commission_amount,
            "status": random.choice(["Earned", "Pending", "Paid"]),
            "period": policy["effective_date"].strftime("%Y-%m"),
            "account_manager": policy["account_manager"],
        })
    
    return pd.DataFrame(commissions)


def generate_kpi_data() -> Dict[str, Any]:
    """Generate KPI metrics for dashboard."""
    return {
        "total_premium": 12_456_789.00,
        "premium_change": 7.2,
        "active_policies": 1_847,
        "policies_change": 3.5,
        "new_business": 456_000.00,
        "new_business_change": 12.8,
        "retention_rate": 94.2,
        "retention_change": 1.5,
        "commission_earned": 1_245_678.00,
        "commission_change": 8.3,
        "pending_renewals": 127,
        "open_quotes": 43,
        "claims_mtd": 23,
        "customer_count": 892,
    }


def get_monthly_revenue() -> pd.DataFrame:
    """Generate monthly revenue data for charts."""
    months = pd.date_range(start=datetime.now() - timedelta(days=365), end=datetime.now(), freq='M')
    
    data = []
    base_revenue = 800000
    for month in months:
        # Add some seasonality and trend
        seasonal_factor = 1 + 0.1 * (month.month in [1, 7, 10])
        trend = 1 + 0.02 * (month.month - 1)  # Growing trend
        noise = random.uniform(0.95, 1.05)
        
        revenue = base_revenue * seasonal_factor * trend * noise
        new_business = revenue * random.uniform(0.15, 0.25)
        renewals = revenue - new_business
        
        data.append({
            "month": month.strftime("%b %Y"),
            "total_revenue": round(revenue, 2),
            "new_business": round(new_business, 2),
            "renewals": round(renewals, 2),
        })
    
    return pd.DataFrame(data)


def get_all_sample_data() -> Dict[str, pd.DataFrame]:
    """Generate all sample data sets."""
    customers = generate_customers(100)
    policies = generate_policies(customers, 200)
    quotes = generate_quotes(customers, 75)
    opportunities = generate_crm_opportunities(customers, 50)
    benefits = generate_benefits_plans(30)
    invoices = generate_invoices(policies, 100)
    tasks = generate_tasks(40)
    commissions = generate_commissions(policies)
    monthly_revenue = get_monthly_revenue()
    kpis = generate_kpi_data()
    
    return {
        "customers": customers,
        "policies": policies,
        "quotes": quotes,
        "opportunities": opportunities,
        "benefits": benefits,
        "invoices": invoices,
        "tasks": tasks,
        "commissions": commissions,
        "monthly_revenue": monthly_revenue,
        "kpis": kpis,
        "employees": pd.DataFrame(EMPLOYEES),
        "carriers": pd.DataFrame({"carrier": CARRIERS}),
    }

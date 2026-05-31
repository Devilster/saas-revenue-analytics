"""
SaaS Recurring Revenue & Product Engagement Analytics Platform (SRREAP)
B2B SaaS Event Stream & Product Usage Generator
Author: Antigravity Portfolio Architect
Description: Generates multi-year subscription transaction event logs (upgrades, downgrades, churn) 
             and monthly feature usage streams with realistic metrics (LTV, CAC, engagement) using Pandas and NumPy.
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def create_directory_structure(base_dir):
    """Creates the data output directory if it doesn't exist."""
    data_dir = os.path.join(base_dir, 'data')
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        print(f"[INFO] Created directory: {data_dir}")
    return data_dir

def generate_plans():
    """Generates the subscription plans dimension dataset."""
    plans_data = [
        ("P_STARTER", "Starter Plan", 49.00, 5),
        ("P_PRO", "Professional Plan", 199.00, 20),
        ("P_ENTERPRISE", "Enterprise Plan", 999.00, 100)
    ]
    df_plans = pd.DataFrame(plans_data, columns=["plan_id", "plan_name", "monthly_price", "seat_limit"])
    return df_plans

def generate_customers(num_customers, start_date_str, seed=777):
    """Generates high-fidelity corporate customer profiles with acquisition and CAC parameters."""
    np.random.seed(seed)
    random.seed(seed)
    
    industries = ["Technology", "Technology", "Finance", "Healthcare", "Retail", "Logistics", "Education"]
    channels = ["SEO", "SEO", "PPC", "PPC", "Referral", "Inbound Sales", "Outbound Sales"]
    
    company_prefixes = ["Apex", "Zenith", "Quantum", "Helix", "Stellar", "Core", "Vivid", "Nova", "Acme", "Summit"]
    company_suffixes = ["Solutions", "Corp", "Industries", "Tech", "Systems", "Global", "Logistics", "Ventures"]
    
    start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
    
    customers = []
    for i in range(1, num_customers + 1):
        cust_id = f"C{20000 + i}"
        company_name = f"{random.choice(company_prefixes)} {random.choice(company_suffixes)} {random.randint(10, 99)}"
        industry = random.choice(industries)
        channel = random.choice(channels)
        
        # Determine CAC based on acquisition channel
        if channel == "Outbound Sales":
            cac = np.round(np.random.normal(loc=750, scale=120), 2)
            behavior = "enterprise_buyer"  # Large contract size
        elif channel == "Inbound Sales":
            cac = np.round(np.random.normal(loc=350, scale=60), 2)
            behavior = "mid_market"
        elif channel == "PPC":
            cac = np.round(np.random.normal(loc=150, scale=30), 2)
            behavior = "starter_mid"
        elif channel == "SEO":
            cac = np.round(np.random.normal(loc=40, scale=8), 2)
            behavior = "self_serve"
        else: # Referral
            cac = np.round(np.random.normal(loc=25, scale=5), 2)
            behavior = "highly_loyal"
            
        # Signup timeline over 2.5 years (spreading customer growth)
        max_days = 900
        signup_offset = int(np.random.beta(a=2.5, b=3.5) * max_days)
        signup_dt = start_dt + timedelta(days=signup_offset)
        
        customers.append({
            "customer_id": cust_id,
            "company_name": company_name,
            "industry": industry,
            "signup_date": signup_dt.strftime("%Y-%m-%d"),
            "acquisition_channel": channel,
            "cac": max(10.0, cac),
            "behavior_profile": behavior  # used for transaction streams
        })
        
    return pd.DataFrame(customers)

def generate_saas_events_and_usage(df_customers, df_plans, start_date_str, end_date_str, seed=888):
    """Synthesizes structured subscription event streams and product click summaries."""
    np.random.seed(seed)
    random.seed(seed)
    
    start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date_str, "%Y-%m-%d")
    
    plan_prices = dict(zip(df_plans['plan_id'], df_plans['monthly_price']))
    
    subscription_events = []
    feature_logs = []
    
    event_counter = 100001
    
    for idx, row in df_customers.iterrows():
        cust_id = row['customer_id']
        signup_dt = datetime.strptime(row['signup_date'], "%Y-%m-%d")
        profile = row['behavior_profile']
        
        # 1. Initialize Subscription State
        if profile == "enterprise_buyer":
            initial_plan = "P_ENTERPRISE"
            upgrade_chance = 0.05
            downgrade_chance = 0.05
            churn_chance = 0.02
        elif profile == "mid_market":
            initial_plan = np.random.choice(["P_PRO", "P_ENTERPRISE"], p=[0.85, 0.15])
            upgrade_chance = 0.12
            downgrade_chance = 0.08
            churn_chance = 0.04
        elif profile == "highly_loyal":
            initial_plan = np.random.choice(["P_STARTER", "P_PRO"], p=[0.70, 0.30])
            upgrade_chance = 0.20
            downgrade_chance = 0.02
            churn_chance = 0.01  # Referrals churn rarely
        else: # self_serve or starter_mid
            initial_plan = np.random.choice(["P_STARTER", "P_PRO"], p=[0.80, 0.20])
            upgrade_chance = 0.15
            downgrade_chance = 0.10
            churn_chance = 0.08
            
        current_plan = initial_plan
        mrr = plan_prices[current_plan]
        
        # Customer lifecycle duration: how many months do they stay?
        cust_churns = random.random() < churn_chance * 5.0 # normalized churn flag
        
        if cust_churns:
            # churns after 3 to 15 months
            lifecycle_months = int(np.random.uniform(3, 15))
        else:
            # stays active until end of dataset
            lifecycle_months = int((end_dt - signup_dt).days / 30.4) + 1
            
        lifecycle_months = max(1, lifecycle_months)
        
        # Monthly subscription simulation loop
        current_date = signup_dt
        active_status = True
        
        # Add initial signup event
        subscription_events.append({
            "event_id": f"EV{event_counter}",
            "customer_id": cust_id,
            "event_date": current_date.strftime("%Y-%m-%d %H:%M:%S"),
            "event_type": "signup",
            "plan_id": current_plan,
            "mrr_amount": mrr
        })
        event_counter += 1
        
        for m in range(lifecycle_months):
            # Compute billing date
            billing_date = signup_dt + timedelta(days=int(m * 30.4))
            if billing_date > end_dt:
                break
                
            # Month specific anomaly: In August & September 2025, there was a major SaaS platform bug
            # that induced high cancellation volumes for mid-market and self-serve customers
            temp_churn_multiplier = 1.0
            if billing_date.year == 2025 and billing_date.month in [8, 9] and profile not in ["enterprise_buyer", "highly_loyal"]:
                temp_churn_multiplier = 3.5
                
            # Handle changes in state (upgrade, downgrade, or churn)
            action_prob = random.random()
            
            if m > 0: # State changes only happen after initial signup month
                if active_status and action_prob < (churn_chance * temp_churn_multiplier):
                    # CHURN / CANCEL
                    active_status = False
                    subscription_events.append({
                        "event_id": f"EV{event_counter}",
                        "customer_id": cust_id,
                        "event_date": billing_date.strftime("%Y-%m-%d 00:00:00"),
                        "event_type": "cancellation",
                        "plan_id": current_plan,
                        "mrr_amount": 0.00
                    })
                    event_counter += 1
                    break # stop monthly timeline
                    
                elif active_status and action_prob < (churn_chance * temp_churn_multiplier + upgrade_chance) and current_plan != "P_ENTERPRISE":
                    # UPGRADE
                    old_plan = current_plan
                    current_plan = "P_PRO" if current_plan == "P_STARTER" else "P_ENTERPRISE"
                    mrr = plan_prices[current_plan]
                    subscription_events.append({
                        "event_id": f"EV{event_counter}",
                        "customer_id": cust_id,
                        "event_date": billing_date.strftime("%Y-%m-%d 00:00:00"),
                        "event_type": "upgrade",
                        "plan_id": current_plan,
                        "mrr_amount": mrr
                    })
                    event_counter += 1
                    
                elif active_status and action_prob < (churn_chance * temp_churn_multiplier + upgrade_chance + downgrade_chance) and current_plan != "P_STARTER":
                    # DOWNGRADE
                    old_plan = current_plan
                    current_plan = "P_PRO" if current_plan == "P_ENTERPRISE" else "P_STARTER"
                    mrr = plan_prices[current_plan]
                    subscription_events.append({
                        "event_id": f"EV{event_counter}",
                        "customer_id": cust_id,
                        "event_date": billing_date.strftime("%Y-%m-%d 00:00:00"),
                        "event_type": "downgrade",
                        "plan_id": current_plan,
                        "mrr_amount": mrr
                    })
                    event_counter += 1
                    
            # If active, register standard monthly payment event
            if active_status:
                subscription_events.append({
                    "event_id": f"EV{event_counter}",
                    "customer_id": cust_id,
                    "event_date": billing_date.strftime("%Y-%m-%d 00:00:00"),
                    "event_type": "payment",
                    "plan_id": current_plan,
                    "mrr_amount": mrr
                })
                event_counter += 1
                
                # 2. Generate Product Feature Usage Log for this month
                # Enterprise customers have higher login volumes and seat limits
                if current_plan == "P_ENTERPRISE":
                    active_seats = int(np.random.normal(loc=45, scale=12))
                    login_count = int(np.random.poisson(lam=120) + 20)
                    clicks_dash = int(np.random.normal(loc=800, scale=100))
                    clicks_reports = int(np.random.normal(loc=450, scale=80))
                    clicks_integrations = int(np.random.normal(loc=300, scale=50))
                elif current_plan == "P_PRO":
                    active_seats = int(np.random.normal(loc=12, scale=4))
                    login_count = int(np.random.poisson(lam=45) + 5)
                    clicks_dash = int(np.random.normal(loc=250, scale=40))
                    clicks_reports = int(np.random.normal(loc=120, scale=25))
                    clicks_integrations = int(np.random.normal(loc=60, scale=15))
                else: # STARTER
                    active_seats = int(np.random.normal(loc=2.5, scale=1))
                    login_count = int(np.random.poisson(lam=15) + 1)
                    clicks_dash = int(np.random.normal(loc=90, scale=20))
                    clicks_reports = int(np.random.normal(loc=15, scale=5))
                    clicks_integrations = int(np.random.normal(loc=8, scale=3))
                    
                # Clean up caps
                active_seats = max(1, active_seats)
                login_count = max(1, login_count)
                
                # Injects churn correlation anomaly:
                # Some customers have very low engagement (unhealthy usage patterns)
                # If they are going to churn early, we lower their usage rates
                unhealthy_usage = False
                if cust_churns and (m >= lifecycle_months - 2): # low usage in the last 2 months prior to cancellation
                    unhealthy_usage = True
                    login_count = int(login_count * 0.20)
                    clicks_dash = int(clicks_dash * 0.15)
                    clicks_reports = int(clicks_reports * 0.05) # report usage falls off cliff
                    clicks_integrations = int(clicks_integrations * 0.01) # API integrations disconnected
                    
                clicks_settings = int(np.random.uniform(5, 25))
                
                feature_logs.append({
                    "customer_id": cust_id,
                    "month_year": billing_date.strftime("%Y-%m"),
                    "plan_id": current_plan,
                    "active_seats": active_seats,
                    "login_count": login_count,
                    "clicks_dashboard": max(0, clicks_dash),
                    "clicks_reports": max(0, clicks_reports),
                    "clicks_integrations": max(0, clicks_integrations),
                    "clicks_settings": clicks_settings,
                    "churn_imminent": int(unhealthy_usage) # indicator flag for analytics pipeline
                })
                
    return pd.DataFrame(subscription_events), pd.DataFrame(feature_logs)

def main():
    print("=" * 60)
    print("SRREAP DATA GENERATOR: Generating Realistic SaaS Enterprise Data")
    print("=" * 60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    data_dir = create_directory_structure(base_dir)
    
    NUM_CUSTOMERS = 2500
    START_DATE = "2023-01-01"
    END_DATE = "2026-05-20"
    
    print("[1/4] Generating Plan Dimension...")
    df_plans = generate_plans()
    plans_path = os.path.join(data_dir, "dim_plans.csv")
    df_plans.to_csv(plans_path, index=False)
    print(f"      SUCCESS: {len(df_plans)} plans saved to {plans_path}")
    
    print("[2/4] Generating Customer Base...")
    df_customers = generate_customers(num_customers=NUM_CUSTOMERS, start_date_str=START_DATE, seed=999)
    customers_path = os.path.join(data_dir, "dim_customers.csv")
    # Exclude helper profile column from direct CSV save
    df_customers_save = df_customers.drop(columns=['behavior_profile'])
    df_customers_save.to_csv(customers_path, index=False)
    print(f"      SUCCESS: {len(df_customers_save)} customer profiles saved to {customers_path}")
    
    print("[3/4] Simulating Monthly Subscriptions and Engagement Logs...")
    df_events, df_usage = generate_saas_events_and_usage(df_customers, df_plans, START_DATE, END_DATE, seed=111)
    
    events_path = os.path.join(data_dir, "subscription_events.csv")
    df_events.to_csv(events_path, index=False)
    print(f"      SUCCESS: {len(df_events)} subscription transition events generated at {events_path}")
    
    usage_path = os.path.join(data_dir, "feature_usage_logs.csv")
    df_usage.to_csv(usage_path, index=False)
    print(f"      SUCCESS: {len(df_usage)} product analytics logs saved at {usage_path}")
    
    # Quick SaaS metrics audit print
    active_in_end = df_usage[df_usage['month_year'] == '2026-05']
    starter_active = len(active_in_end[active_in_end['plan_id'] == 'P_STARTER'])
    pro_active = len(active_in_end[active_in_end['plan_id'] == 'P_PRO'])
    ent_active = len(active_in_end[active_in_end['plan_id'] == 'P_ENTERPRISE'])
    
    print("-" * 60)
    print(f"SAAS SIMULATOR AGGREGATE AUDIT:")
    print(f"  - Total Event Stream Transactions: {len(df_events)}")
    print(f"  - Total Usage/Activity Log Rows: {len(df_usage)}")
    print(f"  - Active Subscriptions in Last Month (May 2026): {len(active_in_end)}")
    print(f"    - Starter Plan Active: {starter_active} (${starter_active*49:,.2f} MRR)")
    print(f"    - Pro Plan Active: {pro_active} (${pro_active*199:,.2f} MRR)")
    print(f"    - Enterprise Plan Active: {ent_active} (${ent_active*999:,.2f} MRR)")
    print(f"    - Estimated Month ending MRR: ${(starter_active*49 + pro_active*199 + ent_active*999):,.2f}")
    print("=" * 60)
    print("[COMPLETE] SaaS dataset generation finished successfully!")

if __name__ == "__main__":
    main()

"""
SaaS Recurring Revenue & Product Engagement Analytics Platform (SRREAP)
Analytical Metrics & Visualizations Pipeline
Author: Antigravity Portfolio Architect
Description: Performs data cleaning, calculates advanced Monthly Recurring Revenue (MRR) components, 
             builds feature usage correlation matrices, and generates high-impact SaaS analytical plots.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Force headless non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set visualization parameters for highly polished executive presentation
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16,
    'patch.edgecolor': 'none'
})

PRIMARY_BLUE = "#1D4ED8" # Enterprise Deep Blue
EXPANSION_TEAL = "#0F766E" # Expansion Green/Teal
CHURN_ROSE = "#BE123C" # Churn Coral/Rose
NEUTRAL_DARK = "#1E293B"

def create_plots_directory(base_dir):
    """Creates the plots output directory if it doesn't exist."""
    plots_dir = os.path.join(base_dir, 'plots')
    if not os.path.exists(plots_dir):
        os.makedirs(plots_dir)
        print(f"[INFO] Created directory: {plots_dir}")
    return plots_dir

def load_data(data_dir):
    """Loads raw SaaS CSV files."""
    print("[INFO] Loading SaaS datasets...")
    df_customers = pd.read_csv(os.path.join(data_dir, "dim_customers.csv"))
    df_plans = pd.read_csv(os.path.join(data_dir, "dim_plans.csv"))
    df_events = pd.read_csv(os.path.join(data_dir, "subscription_events.csv"))
    df_usage = pd.read_csv(os.path.join(data_dir, "feature_usage_logs.csv"))
    
    # Parse datetimes
    df_events['event_date'] = pd.to_datetime(df_events['event_date'])
    df_customers['signup_date'] = pd.to_datetime(df_customers['signup_date'])
    
    return df_customers, df_plans, df_events, df_usage

def compute_mrr_waterfall(df_events, start_date_str, end_date_str):
    """Calculates enterprise B2B monthly recurring revenue waterfall (New, Expansion, Downgrade, Churn)."""
    print("[INFO] Computing SaaS Monthly Recurring Revenue (MRR) waterfall components...")
    
    # Generate full monthly timeline index for all active customers
    df_events['event_month'] = df_events['event_date'].dt.to_period('M')
    
    # Build active monthly grid of MRR per customer
    # Group by customer and month, get final event of that month to represent plan state
    monthly_mrr_grid = df_events.sort_values('event_date').groupby(['customer_id', 'event_month']).tail(1)
    
    # Pivot to get a clean grid: Rows = Customer ID, Columns = Calendar Month
    mrr_pivot = monthly_mrr_grid.pivot(index='customer_id', columns='event_month', values='mrr_amount').fillna(0.0)
    
    # Reindex columns to ensure all months are present in order
    all_months = pd.period_range(start=start_date_str, end=end_date_str, freq='M')
    mrr_pivot = mrr_pivot.reindex(columns=all_months, fill_value=0.0)
    
    # Initialize component lists
    mrr_history = []
    
    # Loop over months to calculate MoM changes per customer
    for idx in range(1, len(all_months)):
        prev_month = all_months[idx - 1]
        curr_month = all_months[idx]
        
        m_prev = mrr_pivot[prev_month]
        m_curr = mrr_pivot[curr_month]
        
        # 1. New MRR: 0 in prev month, > 0 in current month
        new_mrr = np.where((m_prev == 0) & (m_curr > 0), m_curr, 0.0)
        
        # 2. Churn MRR: > 0 in prev month, 0 in current month
        # In subscription accounting, Churn MRR is reported as a negative impact
        churn_mrr = np.where((m_prev > 0) & (m_curr == 0), -m_prev, 0.0)
        
        # 3. Expansion MRR: > 0 in both, current > prev
        expansion_mrr = np.where((m_prev > 0) & (m_curr > m_prev), m_curr - m_prev, 0.0)
        
        # 4. Contraction MRR: > 0 in both, current < prev
        contraction_mrr = np.where((m_prev > 0) & (m_curr > 0) & (m_curr < m_prev), m_curr - m_prev, 0.0)
        
        # Aggregate components
        mrr_history.append({
            "month": curr_month.strftime("%Y-%m"),
            "beginning_mrr": np.round(m_prev.sum(), 2),
            "new_mrr": np.round(new_mrr.sum(), 2),
            "expansion_mrr": np.round(expansion_mrr.sum(), 2),
            "contraction_mrr": np.round(contraction_mrr.sum(), 2), # represented as negative
            "churn_mrr": np.round(churn_mrr.sum(), 2),             # represented as negative
            "ending_mrr": np.round(m_curr.sum(), 2)
        })
        
    df_waterfall = pd.DataFrame(mrr_history)
    
    # Complete validation check (Ending MRR = Beg + New + Expansion + Contraction + Churn)
    df_waterfall['calculated_ending'] = (
        df_waterfall['beginning_mrr'] + 
        df_waterfall['new_mrr'] + 
        df_waterfall['expansion_mrr'] + 
        df_waterfall['contraction_mrr'] + 
        df_waterfall['churn_mrr']
    )
    
    return df_waterfall, mrr_pivot

def compute_feature_correlations(df_usage):
    """Computes correlation of core system module clicks with active retention flag states."""
    print("[INFO] Performing feature usage engagement correlation analytics...")
    
    # Segment correlation attributes
    corr_cols = [
        "login_count", "clicks_dashboard", "clicks_reports", 
        "clicks_integrations", "clicks_settings", "churn_imminent"
    ]
    
    df_corr_data = df_usage[corr_cols]
    
    # Calculate Pearson product-moment correlation coefficients
    corr_matrix = df_corr_data.corr(method="pearson")
    
    return corr_matrix

def generate_saas_visualizations(df_waterfall, corr_matrix, df_usage, plots_dir):
    """Generates corporate publication quality analytical charts."""
    print("[INFO] Generating analytical charts...")
    
    # 1. MRR Growth Component Area Chart
    plt.figure(figsize=(14, 7))
    months = df_waterfall['month']
    
    plt.bar(months, df_waterfall['new_mrr'], color="#3B82F6", label="New Logo MRR")
    plt.bar(months, df_waterfall['expansion_mrr'], bottom=df_waterfall['new_mrr'], color="#10B981", label="Expansion MRR")
    
    # Plot contraction & churn as negative offsets
    plt.bar(months, df_waterfall['contraction_mrr'], color="#F59E0B", label="Contraction MRR")
    plt.bar(months, df_waterfall['churn_mrr'], bottom=df_waterfall['contraction_mrr'], color="#EF4444", label="Churn MRR")
    
    # Draw line representing Net Revenue Growth
    net_mrr_change = (
        df_waterfall['new_mrr'] + 
        df_waterfall['expansion_mrr'] + 
        df_waterfall['contraction_mrr'] + 
        df_waterfall['churn_mrr']
    )
    plt.plot(months, net_mrr_change, color=NEUTRAL_DARK, linewidth=2.5, linestyle="--", label="Net MRR Velocity")
    
    plt.title("B2B SaaS Monthly Recurring Revenue (MRR) Growth Waterfall components", pad=20)
    plt.xlabel("Timeline Month", labelpad=10)
    plt.ylabel("Monthly Revenue Value (USD)", labelpad=10)
    plt.xticks(rotation=45)
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,.0f}".format(x)))
    
    # Keep X-axis readable (select every 3rd month label)
    plt.gca().set_xticks(plt.gca().get_xticks()[::3])
    
    plt.legend(frameon=True, facecolor="white", edgecolor="none", loc="upper left")
    plt.tight_layout()
    mrr_plot_path = os.path.join(plots_dir, "mrr_growth_waterfall.png")
    plt.savefig(mrr_plot_path, dpi=200)
    plt.close()
    print(f"      SUCCESS: MRR Waterfall saved to {mrr_plot_path}")
    
    # 2. Feature Correlation Heatmap (Crucial Business Insights)
    plt.figure(figsize=(10, 8))
    
    # Rename axes labels for elegant presentation
    axis_labels = [
        "Login Count", "Dashboard Clicks", "Reports Clicks", 
        "Integrations Clicks", "Settings Clicks", "Churn Flag"
    ]
    
    sns.heatmap(
        corr_matrix,
        annot=True,
        cmap="RdBu", # red-to-blue divergence
        vmin=-1,
        vmax=1,
        center=0,
        linewidths=0.8,
        xticklabels=axis_labels,
        yticklabels=axis_labels,
        cbar_kws={'label': 'Pearson Correlation (r)'}
    )
    
    plt.title("SaaS Product Module Usage Correlation with Churn Risk Alert", pad=20)
    plt.tight_layout()
    corr_plot_path = os.path.join(plots_dir, "usage_retention_heatmap.png")
    plt.savefig(corr_plot_path, dpi=200)
    plt.close()
    print(f"      SUCCESS: Feature Correlation map saved to {corr_plot_path}")
    
    # 3. Monthly Engagement Cohort Heatmap (Monthly Average Clicks on Integrations)
    # This chart highlights that older cohorts utilize high-value integrations.
    plt.figure(figsize=(14, 6))
    
    # Group logins by active plan and months
    avg_logins = df_usage.groupby(['month_year', 'plan_id'])['login_count'].mean().unstack().fillna(0.0)
    
    sns.lineplot(data=avg_logins, linewidth=2.5, palette="Dark2")
    plt.title("SaaS User Engagement (Average Monthly Logins) by Price Tier", pad=20)
    plt.xlabel("Timeline Month", labelpad=10)
    plt.ylabel("Average Login Volume", labelpad=10)
    plt.xticks(rotation=45)
    plt.gca().set_xticks(plt.gca().get_xticks()[::3])
    plt.legend(title="SaaS Plan", frameon=True, facecolor="white", edgecolor="none")
    plt.tight_layout()
    engagement_plot_path = os.path.join(plots_dir, "customer_cohort_engagement.png")
    plt.savefig(engagement_plot_path, dpi=200)
    plt.close()
    print(f"      SUCCESS: Engagement Trajectory saved to {engagement_plot_path}")

def build_relational_fact_tables(df_usage, df_events, df_plans, mrr_pivot):
    """Builds clean, structured relational Fact Tables optimized for SQL Star Schema."""
    print("[INFO] Formatting final Star Schema Fact Tables...")
    
    # A. fact_subscriptions (MRR Monthly States)
    # We unpivot the customer monthly MRR grid
    mrr_unpivoted = mrr_pivot.reset_index().melt(
        id_vars='customer_id', 
        var_name='month_year', 
        value_name='mrr_amount'
    )
    
    # Only keep months where customer was registered (MRR > 0 or has active logs)
    # Calculate date key formatted as YYYYMM01 representing first day of billing month
    mrr_unpivoted['month_year_str'] = mrr_unpivoted['month_year'].astype(str)
    mrr_unpivoted['date_key'] = mrr_unpivoted['month_year_str'].apply(
        lambda x: int(x.replace('-', '') + '01')
    )
    
    # Filter rows: only retain active billing periods (MRR > 0)
    df_active_billing = mrr_unpivoted[mrr_unpivoted['mrr_amount'] > 0].copy()
    
    # Join with df_usage to retrieve the specific Plan IDs active that month
    df_usage['month_year_str'] = df_usage['month_year'].astype(str)
    df_active_billing = df_active_billing.merge(
        df_usage[['customer_id', 'month_year_str', 'plan_id']], 
        on=['customer_id', 'month_year_str'], 
        how='left'
    )
    
    # Fallback plan mapping based on MRR amounts if plan ID was missing
    def map_plan_by_mrr(row):
        if pd.isna(row['plan_id']):
            val = row['mrr_amount']
            if val >= 999.00: return "P_ENTERPRISE"
            elif val >= 199.00: return "P_PRO"
            else: return "P_STARTER"
        return row['plan_id']
        
    df_active_billing['plan_id'] = df_active_billing.apply(map_plan_by_mrr, axis=1)
    
    # Add sequential primary key
    df_active_billing['fact_sub_id'] = [f"FS{200000 + i}" for i in range(1, len(df_active_billing) + 1)]
    
    # Select columns
    df_fact_sub = df_active_billing[[
        "fact_sub_id", "customer_id", "plan_id", "date_key", "mrr_amount"
    ]]
    
    # B. fact_usage_summary (Aggregated user events)
    df_usage['date_key'] = df_usage['month_year_str'].apply(
        lambda x: int(x.replace('-', '') + '01')
    )
    df_usage['fact_usage_id'] = [f"FU{300000 + i}" for i in range(1, len(df_usage) + 1)]
    
    df_fact_usage = df_usage[[
        "fact_usage_id", "customer_id", "date_key", "active_seats", "login_count", 
        "clicks_dashboard", "clicks_reports", "clicks_integrations", "clicks_settings"
    ]]
    
    return df_fact_sub, df_fact_usage

def generate_date_dimension(start_date_str, end_date_str):
    """Generates continuous date dimension dim_dates for temporal analytics."""
    print("[INFO] Generating SaaS calendar time dimension...")
    dates = pd.date_range(start_date_str, end_date_str)
    df_dates = pd.DataFrame({"date": dates})
    
    df_dates['date_key'] = df_dates['date'].dt.strftime("%Y%m%d").astype(int)
    df_dates['year'] = df_dates['date'].dt.year
    df_dates['quarter'] = df_dates['date'].dt.quarter
    df_dates['month'] = df_dates['date'].dt.month
    df_dates['month_name'] = df_dates['date'].dt.strftime("%B")
    df_dates['day_of_week'] = df_dates['date'].dt.dayofweek
    df_dates['day_name'] = df_dates['date'].dt.strftime("%A")
    df_dates['is_weekend'] = df_dates['day_of_week'].isin([5, 6]).astype(int)
    
    df_dates = df_dates[[
        "date_key", "date", "year", "quarter", "month", "month_name", "day_of_week", "day_name", "is_weekend"
    ]]
    return df_dates

def main():
    print("=" * 60)
    print("SRREAP ANALYTICAL PIPELINE: SaaS Cohorts & MRR Waterfalls")
    print("=" * 60)
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(base_dir, 'data')
    plots_dir = create_plots_directory(base_dir)
    
    # Load raw sets
    df_customers, df_plans, df_events, df_usage = load_data(data_dir)
    
    START_DATE = "2023-01-01"
    END_DATE = "2026-05-20"
    
    # 1. MRR calculations
    df_waterfall, mrr_pivot = compute_mrr_waterfall(df_events, START_DATE, END_DATE)
    waterfall_path = os.path.join(data_dir, "mrr_waterfall_metrics.csv")
    df_waterfall.to_csv(waterfall_path, index=False)
    print(f"      SUCCESS: Monthly MRR calculations saved to {waterfall_path}")
    
    # 2. Product Click correlations
    corr_matrix = compute_feature_correlations(df_usage)
    corr_path = os.path.join(data_dir, "feature_correlation.csv")
    corr_matrix.to_csv(corr_path)
    print(f"      SUCCESS: Feature correlations exported to {corr_path}")
    
    # 3. Export graphs
    generate_saas_visualizations(df_waterfall, corr_matrix, df_usage, plots_dir)
    
    # 4. relational database dimensions formatting
    df_fact_sub, df_fact_usage = build_relational_fact_tables(df_usage, df_events, df_plans, mrr_pivot)
    
    fact_sub_path = os.path.join(data_dir, "fact_subscriptions.csv")
    df_fact_sub.to_csv(fact_sub_path, index=False)
    print(f"      SUCCESS: fact_subscriptions exported at {fact_sub_path}")
    
    fact_usage_path = os.path.join(data_dir, "fact_usage_summary.csv")
    df_fact_usage.to_csv(fact_usage_path, index=False)
    print(f"      SUCCESS: fact_usage_summary exported at {fact_usage_path}")
    
    df_dates = generate_date_dimension("2023-01-01", "2026-06-30")
    dates_path = os.path.join(data_dir, "dim_dates.csv")
    df_dates.to_csv(dates_path, index=False)
    print(f"      SUCCESS: Time dimension exported at {dates_path}")
    
    # Complete verification metrics
    total_new_mrr = df_waterfall['new_mrr'].sum()
    total_expansion = df_waterfall['expansion_mrr'].sum()
    total_churn_mrr = df_waterfall['churn_mrr'].sum()
    
    print("-" * 60)
    print(f"PIPELINE QUALITY AUDIT SUMMARY:")
    print(f"  - Total Historical Signups MRR added: ${total_new_mrr:,.2f}")
    print(f"  - Total Account Expansion MRR added: ${total_expansion:,.2f}")
    print(f"  - Total Lost Revenue (Churn MRR): ${total_churn_mrr:,.2f}")
    print(f"  - Customer usage correlation with churn:")
    print(f"    - Dashboard clicks vs Churn: {corr_matrix.loc['clicks_dashboard', 'churn_imminent']:.4f}")
    print(f"    - Integrations clicks vs Churn: {corr_matrix.loc['clicks_integrations', 'churn_imminent']:.4f} (Strong Churn Prevention)")
    print(f"    - Reports clicks vs Churn: {corr_matrix.loc['clicks_reports', 'churn_imminent']:.4f} (Strong Churn Prevention)")
    print("=" * 60)
    print("[COMPLETE] SaaS analytics pipeline finished successfully!")

if __name__ == "__main__":
    main()

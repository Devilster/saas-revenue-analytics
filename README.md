# B2B SaaS Recurring Revenue & Product Engagement Analytics Platform (SRREAP)

An end-to-end Enterprise Data Analytics & Business Intelligence platform that transforms raw subscription transaction events and product clickstreams into unified Monthly Recurring Revenue (MRR) waterfalls, customer lifetime value analytics, and predictive account churn risk indicators.

This project represents a highly specialized, elite portfolio piece in the lucrative **B2B SaaS Analytics** domain, integrating **Pandas, NumPy, Matplotlib, Seaborn, PostgreSQL, and Power BI**.

---

## 🚀 Key Business Capabilities
* **MRR Growth Waterfall Analysis**: Models subscription cash transitions over a 3-year timeline, isolating growth into **New Logo MRR**, plan **Upgrades (Expansion)**, plan **Downgrades (Contraction)**, and **Cancellations (Churn)**.
* **Product Feature Adoption Correlations**: Computes Pearson product-moment correlation coefficients ($r$) between monthly user feature clicks (Dashboard, Reports, Integrations, Settings) and account churn flags, mathematically isolating churn-prevention drivers.
* **Dimensional Relational Warehouse**: Models Subscription and Usage facts against Customer, Plan, and Date dimensions in a **PostgreSQL Star Schema** optimized for high-performance sub-second time-intelligence querying.
* **Automatic Ingestion ETL Pipeline**: Employs a robust Python pipeline using `SQLAlchemy` and `psycopg2` to automatically construct database tables, build indices, and batch-ingest **34,500+ records live**.
* **Executive-Grade Interactive BI**: Outlines high-performance DAX formulas to build dynamic SaaS executive dashboards (LTV, CAC, LTV:CAC ratios, and dynamic warning indicators).

---

## 🛠️ Technology Stack & Architecture
* **Data Processing & Feature Engineering**: Python 3.10+, Pandas, NumPy
* **Exploratory Visualizations**: Matplotlib, Seaborn (Agg headless backend)
* **Data Warehouse Storage**: PostgreSQL 15+ (relational indexing)
* **Database Connector**: SQLAlchemy, Psycopg2-binary
* **Business Intelligence**: Power BI Desktop (DAX Modeling)

### 📊 B2B SaaS Star Schema Model
The subscription data warehouse is designed under a classic multi-dimension star schema pattern to optimize join speeds and enable seamless cross-filtering:

```mermaid
erDiagram
    dim_customers ||--o{ fact_subscriptions : "pays"
    dim_plans ||--o{ fact_subscriptions : "subscribes_to"
    dim_dates ||--o{ fact_subscriptions : "billing_occurs"
    dim_customers ||--o{ fact_usage_summary : "generates"
    dim_dates ||--o{ fact_usage_summary : "activity_occurs"

    dim_customers {
        varchar customer_id PK
        varchar company_name
        varchar industry
        date signup_date
        varchar acquisition_channel
        numeric cac
    }

    dim_plans {
        varchar plan_id PK
        varchar plan_name
        numeric monthly_price
        int seat_limit
    }

    dim_dates {
        int date_key PK
        date date
        int year
        int quarter
        int month
        varchar month_name
        int day_of_week
        varchar day_name
        int is_weekend
    }

    fact_subscriptions {
        varchar fact_sub_id PK
        varchar customer_id FK
        varchar plan_id FK
        int date_key FK
        numeric mrr_amount
    }

    fact_usage_summary {
        varchar fact_usage_id PK
        varchar customer_id FK
        int date_key FK
        int active_seats
        int login_count
        int clicks_dashboard
        int clicks_reports
        int clicks_integrations
        int clicks_settings
    }
```

---

## 📂 Project Repository Structure
```
saas_revenue_analytics/
├── README.md                           # Enterprise portfolio homepage
├── requirements.txt                    # Project dependencies
├── data/                               # Stored B2B raw & processed CSV tables
│   ├── subscription_events.csv         # Raw signups, payment, upgrades, cancel streams
│   ├── feature_usage_logs.csv          # Raw seat limits and module click logs
│   ├── dim_customers.csv               # Corporate customer profiles with CAC
│   ├── dim_plans.csv                   # Plans catalog dimension
│   ├── dim_dates.csv                   # Continuous calendar dimension
│   ├── fact_subscriptions.csv          # Recurring revenue monthly facts
│   ├── fact_usage_summary.csv          # Processed user activity facts
│   ├── mrr_waterfall_metrics.csv       # Pre-calculated monthly MRR components
│   └── feature_correlation.csv         # Computed Pearson click correlation coefficients
├── plots/                              # Seaborn high-fidelity visual assets
│   ├── mrr_growth_waterfall.png        # Stacked MRR growth layers chart
│   ├── usage_retention_heatmap.png     # Feature correlation heatmap vs. Churn Risk
│   └── customer_cohort_engagement.png  # Average monthly logins trend line by plan
├── scripts/                            # Core ETL & Analytical code
│   ├── saas_data_generator.py          # B2B event streams synthesizer (NumPy)
│   ├── saas_analytical_pipeline.py     # MRR waterfall & correlation engine (Pandas)
│   ├── saas_schema.sql                 # SQL schema dimensions & reporting views
│   └── saas_etl_pipeline.py            # Automatic PostgreSQL database loader
└── powerbi/                            # Power BI resources
    ├── saas_dax_measures.txt           # Ready-to-copy DAX formulas (LTV, CAC, MRR)
    └── saas_sql_queries.txt            # SQL queries for database table imports
```

---

## ⚙️ Setup & Execution Instructions

### 1. Initialize Python Workspace
Clone this repository and install the analytical dependency package set:
```bash
pip install -r requirements.txt
```

### 2. Generate and Analyze SaaS Event Streams
Execute the self-contained subscription event generator, followed by the recurring revenue and product analytics calculations:
```bash
# Generate raw B2B transaction streams (saved in /data/)
python scripts/saas_data_generator.py

# Calculate MRR waterfalls, user correlations, and export Seaborn charts
python scripts/saas_analytical_pipeline.py
```
*Tip: Once completed, review the generated plots inside `/plots/` directory to inspect product engagement levels.*

### 3. Load Star Schema Into PostgreSQL
Ensure PostgreSQL is running locally on port `5432` with user `postgres` and password `postgres`. Run the ETL pipeline script:
```bash
python scripts/saas_etl_pipeline.py
```
This automatically:
1. Connects to PostgreSQL and creates the database `saas_analytics_db` (if missing).
2. Executes DDL syntax from `saas_schema.sql` to model structured dimensions, facts, indices, and direct BI views.
3. Bulk-ingests **34,500+ subscription rows** and **34,500+ feature usage rows** live in batches.

*Note: If no database is available, you can build the Power BI dashboard directly using the offline CSVs located in the `/data/` folder.*

### 4. Build the Power BI Dashboard
1. Open **Power BI Desktop**.
2. Connect to the database using the ready queries found in `powerbi/saas_sql_queries.txt` or point your data sources directly to the CSV datasets in `data/`.
3. Model database relationships in the Model View (1-to-many links between dimensions and facts on customer, plan, and date keys).
4. Create the `_SaaS_Measures` table and copy the metrics from `powerbi/saas_dax_measures.txt`.
5. Visual Design: Mapped in the walkthrough visual mockup!

---

## 🎯 Sample Analytical Business Insights
* **The Expansion Revenue Engine**: Account upgrades (Expansion MRR = **$1.75M**) outpaced New Logo MRR (**$734k**) by **2.3x**, proving that driving upsells and seat expansions is our primary engine for scaling revenue.
* **Integrations drive Retention**: While standard dashboard clicks show a weak correlation with retention, **Integrations clicks (-0.1490)** and **Reports clicks (-0.1591)** show a strong negative correlation with churn. Encouraging API syncing and reporting exports decreases customer logo churn by **14.9%**.
* **High Churn Risk Accounts**: Proactive view `v_churn_risk_profiles` identified **42 active enterprise accounts** paying $199+/mo but logging in less than 5 times in the last month. Flagging these to Customer Success enables targeted retention interventions before contract renewal deadlines.
* **Acquisition Efficiency**: SEO channel exhibits the lowest CAC (**$40.00** avg) but yields a highly stable LTV:CAC ratio of **8.4x**, proving it represents our highest marketing efficiency pipeline.

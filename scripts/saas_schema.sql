-- ============================================================================
-- SaaS Recurring Revenue & Product Engagement Analytics Platform (SRREAP)
-- Relational Star Schema Database DDL Script
-- Target Database: PostgreSQL
-- Author: Antigravity Portfolio Architect
-- ============================================================================

-- Drop existing tables to ensure clean, repeatable runs
DROP VIEW IF EXISTS v_churn_risk_profiles CASCADE;
DROP VIEW IF EXISTS v_saas_metrics CASCADE;
DROP TABLE IF EXISTS fact_usage_summary CASCADE;
DROP TABLE IF EXISTS fact_subscriptions CASCADE;
DROP TABLE IF EXISTS dim_dates CASCADE;
DROP TABLE IF EXISTS dim_plans CASCADE;
DROP TABLE IF EXISTS dim_customers CASCADE;

-- ----------------------------------------------------------------------------
-- 1. CUSTOMER DIMENSION (dim_customers)
--    Static corporate profiles with B2B industry and Customer Acquisition Cost.
-- ----------------------------------------------------------------------------
CREATE TABLE dim_customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    signup_date DATE NOT NULL,
    acquisition_channel VARCHAR(100) NOT NULL,
    cac NUMERIC(10, 2) NOT NULL CHECK (cac >= 0)
);

CREATE INDEX idx_saas_cust_industry ON dim_customers(industry);
CREATE INDEX idx_saas_cust_channel ON dim_customers(acquisition_channel);

-- ----------------------------------------------------------------------------
-- 2. PLANS DIMENSION (dim_plans)
--    SaaS product catalogs detailing price tiers and license limits.
-- ----------------------------------------------------------------------------
CREATE TABLE dim_plans (
    plan_id VARCHAR(50) PRIMARY KEY,
    plan_name VARCHAR(100) NOT NULL,
    monthly_price NUMERIC(10, 2) NOT NULL CHECK (monthly_price >= 0),
    seat_limit INT NOT NULL CHECK (seat_limit > 0)
);

-- ----------------------------------------------------------------------------
-- 3. DATE DIMENSION (dim_dates)
--    Continuous calendar helper table for time intelligence calculations.
-- ----------------------------------------------------------------------------
CREATE TABLE dim_dates (
    date_key INT PRIMARY KEY,
    date DATE UNIQUE NOT NULL,
    year INT NOT NULL,
    quarter INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(30) NOT NULL,
    day_of_week INT NOT NULL,
    day_name VARCHAR(30) NOT NULL,
    is_weekend INT NOT NULL
);

CREATE INDEX idx_saas_dates_ym ON dim_dates(year, month);

-- ----------------------------------------------------------------------------
-- 4. SUBSCRIPTION FACT TABLE (fact_subscriptions)
--    Tracks monthly MRR occurrences per customer account.
-- ----------------------------------------------------------------------------
CREATE TABLE fact_subscriptions (
    fact_sub_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL REFERENCES dim_customers(customer_id) ON DELETE CASCADE,
    plan_id VARCHAR(50) NOT NULL REFERENCES dim_plans(plan_id) ON DELETE CASCADE,
    date_key INT NOT NULL REFERENCES dim_dates(date_key) ON DELETE CASCADE,
    mrr_amount NUMERIC(10, 2) NOT NULL CHECK (mrr_amount >= 0)
);

CREATE INDEX idx_fact_sub_cust ON fact_subscriptions(customer_id);
CREATE INDEX idx_fact_sub_plan ON fact_subscriptions(plan_id);
CREATE INDEX idx_fact_sub_date ON fact_subscriptions(date_key);

-- ----------------------------------------------------------------------------
-- 5. FEATURE USAGE FACT TABLE (fact_usage_summary)
--    Aggregated monthly product analytics (login logs and click maps).
-- ----------------------------------------------------------------------------
CREATE TABLE fact_usage_summary (
    fact_usage_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL REFERENCES dim_customers(customer_id) ON DELETE CASCADE,
    date_key INT NOT NULL REFERENCES dim_dates(date_key) ON DELETE CASCADE,
    active_seats INT NOT NULL CHECK (active_seats >= 0),
    login_count INT NOT NULL CHECK (login_count >= 0),
    clicks_dashboard INT NOT NULL CHECK (clicks_dashboard >= 0),
    clicks_reports INT NOT NULL CHECK (clicks_reports >= 0),
    clicks_integrations INT NOT NULL CHECK (clicks_integrations >= 0),
    clicks_settings INT NOT NULL CHECK (clicks_settings >= 0)
);

CREATE INDEX idx_fact_usage_cust ON fact_usage_summary(customer_id);
CREATE INDEX idx_fact_usage_date ON fact_usage_summary(date_key);

-- ============================================================================
-- REPORTING VIEWS FOR POWER BI IMPORT AND EXECUTIVE REPORTING
-- ============================================================================

-- ----------------------------------------------------------------------------
-- View A: Monthly SaaS Metrics Summarizer
-- Computes aggregated MRR, Active Logos, ARPU, Churn Indicators, and LTV:CAC.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_saas_metrics AS
WITH monthly_cohort_aggregates AS (
    SELECT 
        d.year,
        d.month,
        d.month_name,
        COUNT(DISTINCT s.customer_id) AS active_logos,
        SUM(s.mrr_amount) AS total_mrr,
        ROUND(AVG(s.mrr_amount), 2) AS arpu,
        AVG(c.cac) AS average_cac
    FROM fact_subscriptions s
    JOIN dim_dates d ON s.date_key = d.date_key
    JOIN dim_customers c ON s.customer_id = c.customer_id
    GROUP BY d.year, d.month, d.month_name
),
monthly_churn_rates AS (
    SELECT 
        d.year,
        d.month,
        -- Simple calculation: Customers active in month M-1 who are not active in month M
        COUNT(DISTINCT prev.customer_id) AS churned_logos
    FROM fact_subscriptions prev
    JOIN dim_dates d_prev ON prev.date_key = d_prev.date_key
    -- Shift dates by 1 month to compute next month
    JOIN dim_dates d ON (d_prev.year * 12 + d_prev.month + 1) = (d.year * 12 + d.month) AND d.date = d_prev.date + INTERVAL '1 month'
    LEFT JOIN fact_subscriptions curr ON prev.customer_id = curr.customer_id AND curr.date_key = d.date_key
    WHERE curr.customer_id IS NULL
    GROUP BY d.year, d.month
)
SELECT 
    m.year,
    m.month_name,
    m.active_logos,
    m.total_mrr,
    m.arpu,
    COALESCE(c.churned_logos, 0) AS churned_logos,
    -- Logo Churn rate %
    ROUND((COALESCE(c.churned_logos, 0)::NUMERIC / NULLIF(m.active_logos, 0)) * 100, 2) AS logo_churn_pct,
    -- Customer Lifetime Value (ARPU / Churn Rate)
    ROUND(
        m.arpu / NULLIF(COALESCE(c.churned_logos, 0)::NUMERIC / NULLIF(m.active_logos, 0), 0), 
        2
    ) AS estimated_ltv,
    -- LTV:CAC Ratio (Enterprise target > 3.0x)
    ROUND(
        (m.arpu / NULLIF(COALESCE(c.churned_logos, 0)::NUMERIC / NULLIF(m.active_logos, 0), 0)) / NULLIF(m.average_cac, 0),
        2
    ) AS ltv_cac_ratio
FROM monthly_cohort_aggregates m
LEFT JOIN monthly_churn_rates c ON m.year = c.year AND m.month = c.month
ORDER BY m.year, m.month;

-- ----------------------------------------------------------------------------
-- View B: Churn Risk Health Profile Indicators
-- Flags active paying corporate accounts with alarmingly low engagement levels.
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_churn_risk_profiles AS
SELECT 
    c.customer_id,
    c.company_name,
    c.industry,
    c.acquisition_channel,
    p.plan_name,
    s.mrr_amount AS current_mrr,
    u.login_count AS monthly_logins,
    u.clicks_integrations AS api_usage,
    u.clicks_reports AS report_exports,
    CASE 
        WHEN u.login_count < 5 AND s.mrr_amount >= 199.00 THEN 'CRITICAL RISK (Low Login High Tier)'
        WHEN u.clicks_integrations = 0 AND u.clicks_reports = 0 THEN 'WARNING (Low Feature Adoption)'
        ELSE 'Healthy'
    END AS risk_tier
FROM fact_subscriptions s
JOIN dim_customers c ON s.customer_id = c.customer_id
JOIN dim_plans p ON s.plan_id = p.plan_id
JOIN fact_usage_summary u ON s.customer_id = u.customer_id AND s.date_key = u.date_key
-- Filter for latest active month in dataset to isolate active churn flags
WHERE s.date_key = (SELECT MAX(date_key) FROM fact_subscriptions)
ORDER BY risk_tier DESC, current_mrr DESC;

-- ============================================================================
-- Telecom customer churn - analysis queries
-- Each block starts with "-- name: <query_name>" so Python can load it by name
-- (see src/sql_utils.py).  Tables: customers, services, accounts.
-- "Churned" means accounts.churn = 'Yes' (the customer left in the last month).
-- ============================================================================

-- name: master_customers
-- One row per customer: demographics + services + account details.
SELECT
    c.customer_id, c.gender, c.senior_citizen, c.partner, c.dependents,
    s.tenure, s.phone_service, s.multiple_lines, s.internet_service,
    s.online_security, s.online_backup, s.device_protection, s.tech_support,
    s.streaming_tv, s.streaming_movies,
    a.contract, a.paperless_billing, a.payment_method,
    a.monthly_charges, a.total_charges, a.churn
FROM customers c
JOIN services s ON s.customer_id = c.customer_id
JOIN accounts a ON a.customer_id = c.customer_id;

-- name: churn_overall
SELECT
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct,
    ROUND(SUM(a.monthly_charges), 2)                AS monthly_revenue,
    ROUND(SUM(CASE WHEN a.churn = 'Yes' THEN a.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost
FROM accounts a;

-- name: churn_by_contract
SELECT
    a.contract,
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM accounts a
GROUP BY a.contract
ORDER BY churn_rate_pct DESC;

-- name: churn_by_internet
SELECT
    s.internet_service,
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(a.monthly_charges), 2)                AS avg_monthly_charges
FROM services s
JOIN accounts a ON a.customer_id = s.customer_id
GROUP BY s.internet_service
ORDER BY churn_rate_pct DESC;

-- name: churn_by_tenure_band
SELECT
    CASE
        WHEN s.tenure <= 12 THEN '0-12 months'
        WHEN s.tenure <= 24 THEN '13-24 months'
        WHEN s.tenure <= 48 THEN '25-48 months'
        ELSE '49-72 months'
    END                                             AS tenure_band,
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM services s
JOIN accounts a ON a.customer_id = s.customer_id
GROUP BY tenure_band
ORDER BY MIN(s.tenure);

-- name: churn_by_payment
SELECT
    a.payment_method,
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM accounts a
GROUP BY a.payment_method
ORDER BY churn_rate_pct DESC;

-- name: revenue_lost_by_contract
-- Monthly recurring revenue (MRR) walking out of the door, by contract type.
SELECT
    a.contract,
    ROUND(SUM(a.monthly_charges), 2)                AS monthly_revenue,
    ROUND(SUM(CASE WHEN a.churn = 'Yes' THEN a.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost,
    ROUND(100.0 * SUM(CASE WHEN a.churn = 'Yes' THEN a.monthly_charges ELSE 0 END) / SUM(a.monthly_charges), 2) AS pct_revenue_lost
FROM accounts a
GROUP BY a.contract
ORDER BY monthly_revenue_lost DESC;

-- name: risk_segments
-- Contract x internet service segments with at least 100 customers (HAVING).
SELECT
    a.contract,
    s.internet_service,
    COUNT(*)                                        AS customers,
    SUM(a.churn = 'Yes')                            AS churned,
    ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM accounts a
JOIN services s ON s.customer_id = a.customer_id
GROUP BY a.contract, s.internet_service
HAVING COUNT(*) >= 100
ORDER BY churn_rate_pct DESC;

-- name: addon_effect
-- Churn rate of internet customers with vs without each add-on service.
SELECT 'Online security' AS addon, s.online_security   AS has_addon, COUNT(*) AS customers,
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.online_security
UNION ALL
SELECT 'Tech support', s.tech_support, COUNT(*),
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2)
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.tech_support
UNION ALL
SELECT 'Online backup', s.online_backup, COUNT(*),
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2)
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.online_backup
UNION ALL
SELECT 'Device protection', s.device_protection, COUNT(*),
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2)
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.device_protection
UNION ALL
SELECT 'Streaming TV', s.streaming_tv, COUNT(*),
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2)
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.streaming_tv
UNION ALL
SELECT 'Streaming movies', s.streaming_movies, COUNT(*),
       ROUND(100.0 * SUM(a.churn = 'Yes') / COUNT(*), 2)
FROM services s JOIN accounts a ON a.customer_id = s.customer_id
WHERE s.internet_service <> 'No' GROUP BY s.streaming_movies;

-- name: above_average_charges
-- Subquery: customers paying more than the average monthly bill, and their churn rate.
SELECT
    COUNT(*)                                        AS customers,
    ROUND(100.0 * SUM(churn = 'Yes') / COUNT(*), 2) AS churn_rate_pct
FROM accounts
WHERE monthly_charges > (SELECT AVG(monthly_charges) FROM accounts);

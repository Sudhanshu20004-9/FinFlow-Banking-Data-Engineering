
-- ============================================
-- FINFLOW - ADVANCED SQL ANALYTICS
-- ============================================

-- 1. Overall Banking KPIs

SELECT
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT customer_key) AS total_customers,
    SUM(transaction_amount) AS total_transaction_value,
    ROUND(AVG(transaction_amount), 2) AS avg_transaction,
    SUM(is_fraud) AS fraud_transactions,
    ROUND(100.0 * SUM(is_fraud) / COUNT(*), 2)
        AS fraud_rate
FROM fact_transactions;


-- 2. Monthly Transaction Trends

SELECT
    DATE_TRUNC('month', date_key)::DATE AS month,
    COUNT(*) AS total_transactions,
    SUM(transaction_amount) AS transaction_value,
    SUM(is_fraud) AS fraud_transactions
FROM fact_transactions
GROUP BY 1
ORDER BY 1;


-- 3. State-wise Transaction Analysis

SELECT
    l.state,
    COUNT(*) AS total_transactions,
    SUM(f.transaction_amount) AS transaction_value,
    SUM(f.is_fraud) AS fraud_transactions,
    ROUND(100.0 * SUM(f.is_fraud) / COUNT(*), 2)
        AS fraud_rate
FROM fact_transactions f
JOIN dim_location l
    ON f.location_key = l.location_key
GROUP BY l.state
ORDER BY transaction_value DESC;


-- 4. Top 10 Customers by Transaction Value
-- Concepts: CTE and DENSE_RANK

WITH customer_summary AS (
    SELECT
        c.customer_id,
        COUNT(*) AS total_transactions,
        SUM(f.transaction_amount) AS total_value
    FROM fact_transactions f
    JOIN dim_customer c
        ON f.customer_key = c.customer_key
    GROUP BY c.customer_id
),
ranked_customers AS (
    SELECT *,
        DENSE_RANK() OVER (
            ORDER BY total_value DESC
        ) AS customer_rank
    FROM customer_summary
)
SELECT *
FROM ranked_customers
WHERE customer_rank <= 10
ORDER BY customer_rank, customer_id;


-- 5. Month-over-Month Transaction Growth
-- Concepts: CTE and LAG

WITH monthly_summary AS (
    SELECT
        DATE_TRUNC('month', date_key)::DATE AS month,
        SUM(transaction_amount) AS total_value
    FROM fact_transactions
    GROUP BY 1
),
growth_summary AS (
    SELECT *,
        LAG(total_value) OVER (
            ORDER BY month
        ) AS previous_month_value
    FROM monthly_summary
)
SELECT
    month,
    total_value,
    previous_month_value,
    ROUND(
        100.0 * (total_value - previous_month_value)
        / NULLIF(previous_month_value, 0), 2
    ) AS growth_percentage
FROM growth_summary
ORDER BY month;


-- 6. Fraud Analysis by Banking Channel

SELECT
    c.channel,
    COUNT(*) AS total_transactions,
    SUM(f.is_fraud) AS fraud_transactions,
    ROUND(
        100.0 * SUM(f.is_fraud) / COUNT(*), 2
    ) AS fraud_rate,
    SUM(
        CASE WHEN f.is_fraud = 1
        THEN f.transaction_amount ELSE 0 END
    ) AS fraud_flagged_value
FROM fact_transactions f
JOIN dim_channel c
    ON f.channel_key = c.channel_key
GROUP BY c.channel
ORDER BY fraud_rate DESC;


-- 7. Cumulative Monthly Transaction Value
-- Concepts: CTE and Window Aggregation

WITH monthly_summary AS (
    SELECT
        DATE_TRUNC('month', date_key)::DATE AS month,
        SUM(transaction_amount) AS monthly_value
    FROM fact_transactions
    GROUP BY 1
)
SELECT
    month,
    monthly_value,
    SUM(monthly_value) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_value
FROM monthly_summary
ORDER BY month;


-- 8. Transaction Success Rate by Payment Type
-- Concepts: CASE WHEN and JOIN

SELECT
    t.transaction_type,
    COUNT(*) AS total_transactions,
    SUM(
        CASE WHEN f.transaction_status = 'Success'
        THEN 1 ELSE 0 END
    ) AS successful_transactions,
    ROUND(
        100.0 * SUM(
            CASE WHEN f.transaction_status = 'Success'
            THEN 1 ELSE 0 END
        ) / COUNT(*), 2
    ) AS success_rate
FROM fact_transactions f
JOIN dim_transaction_type t
    ON f.type_key = t.type_key
GROUP BY t.transaction_type
ORDER BY success_rate DESC;

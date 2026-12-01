
-- Populate customer dimension
INSERT INTO dim_customer (customer_id)
SELECT DISTINCT customer_id
FROM staging_transactions
ON CONFLICT (customer_id) DO NOTHING;

-- Populate date dimension
INSERT INTO dim_date (
    date_key, year, month, day, day_of_week, quarter
)
SELECT DISTINCT
    transaction_date,
    transaction_year,
    transaction_month,
    transaction_day,
    day_of_week,
    EXTRACT(QUARTER FROM transaction_date)::INTEGER
FROM staging_transactions
ON CONFLICT (date_key) DO NOTHING;

-- Populate transaction type dimension
INSERT INTO dim_transaction_type (transaction_type)
SELECT DISTINCT transaction_type
FROM staging_transactions
ON CONFLICT (transaction_type) DO NOTHING;

-- Populate channel dimension
INSERT INTO dim_channel (channel)
SELECT DISTINCT channel
FROM staging_transactions
ON CONFLICT (channel) DO NOTHING;

-- Populate location dimension
INSERT INTO dim_location (state)
SELECT DISTINCT state
FROM staging_transactions
ON CONFLICT (state) DO NOTHING;

-- Populate merchant dimension
INSERT INTO dim_merchant (merchant_category)
SELECT DISTINCT merchant_category
FROM staging_transactions
ON CONFLICT (merchant_category) DO NOTHING;

-- Populate transaction fact table
INSERT INTO fact_transactions (
    transaction_id,
    customer_key,
    date_key,
    type_key,
    channel_key,
    location_key,
    merchant_key,
    transaction_time,
    transaction_hour,
    account_type,
    transaction_amount,
    transaction_direction,
    account_balance,
    credit_score,
    credit_score_category,
    has_loan,
    loan_type,
    emi_amount,
    transaction_status,
    kyc_status,
    is_fraud
)
SELECT
    s.transaction_id,
    c.customer_key,
    d.date_key,
    t.type_key,
    ch.channel_key,
    l.location_key,
    m.merchant_key,
    s.transaction_time,
    s.transaction_hour,
    s.account_type,
    s.transaction_amount,
    s.transaction_direction,
    s.account_balance,
    s.credit_score,
    s.credit_score_category,
    s.has_loan,
    s.loan_type,
    s.emi_amount,
    s.transaction_status,
    s.kyc_status,
    s.is_fraud
FROM staging_transactions s
JOIN dim_customer c
    ON s.customer_id = c.customer_id
JOIN dim_date d
    ON s.transaction_date = d.date_key
JOIN dim_transaction_type t
    ON s.transaction_type = t.transaction_type
JOIN dim_channel ch
    ON s.channel = ch.channel
JOIN dim_location l
    ON s.state = l.state
JOIN dim_merchant m
    ON s.merchant_category = m.merchant_category
ON CONFLICT (transaction_id) DO NOTHING;


-- =============================================
-- FINFLOW - BANKING DATA WAREHOUSE
-- =============================================

-- 1. Staging Table

CREATE TABLE IF NOT EXISTS staging_transactions (
    transaction_id VARCHAR(30),
    customer_id VARCHAR(30),
    transaction_date DATE,
    transaction_time TIME,
    account_type VARCHAR(50),
    transaction_type VARCHAR(50),
    transaction_amount NUMERIC(18,2),
    transaction_direction VARCHAR(20),
    account_balance NUMERIC(18,2),
    merchant_category VARCHAR(100),
    state VARCHAR(50),
    credit_score INTEGER,
    has_loan SMALLINT,
    loan_type VARCHAR(50),
    emi_amount NUMERIC(18,2),
    transaction_status VARCHAR(30),
    channel VARCHAR(50),
    kyc_status VARCHAR(30),
    is_fraud SMALLINT,
    transaction_hour INTEGER,
    transaction_year INTEGER,
    transaction_month INTEGER,
    transaction_day INTEGER,
    day_of_week VARCHAR(20),
    credit_score_category VARCHAR(30)
);

-- 2. Customer Dimension

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id VARCHAR(30) UNIQUE NOT NULL
);

-- 3. Date Dimension

CREATE TABLE IF NOT EXISTS dim_date (
    date_key DATE PRIMARY KEY,
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,
    day_of_week VARCHAR(20),
    quarter INTEGER
);

-- 4. Transaction Type Dimension

CREATE TABLE IF NOT EXISTS dim_transaction_type (
    type_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    transaction_type VARCHAR(50) UNIQUE NOT NULL
);

-- 5. Channel Dimension

CREATE TABLE IF NOT EXISTS dim_channel (
    channel_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    channel VARCHAR(50) UNIQUE NOT NULL
);

-- 6. Location Dimension

CREATE TABLE IF NOT EXISTS dim_location (
    location_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    state VARCHAR(50) UNIQUE NOT NULL
);

-- 7. Merchant Dimension

CREATE TABLE IF NOT EXISTS dim_merchant (
    merchant_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    merchant_category VARCHAR(100) UNIQUE NOT NULL
);

-- 8. Transaction Fact Table

CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id VARCHAR(30) PRIMARY KEY,

    customer_key INTEGER NOT NULL
        REFERENCES dim_customer(customer_key),

    date_key DATE NOT NULL
        REFERENCES dim_date(date_key),

    type_key INTEGER NOT NULL
        REFERENCES dim_transaction_type(type_key),

    channel_key INTEGER NOT NULL
        REFERENCES dim_channel(channel_key),

    location_key INTEGER NOT NULL
        REFERENCES dim_location(location_key),

    merchant_key INTEGER NOT NULL
        REFERENCES dim_merchant(merchant_key),

    transaction_time TIME,
    transaction_hour INTEGER,
    account_type VARCHAR(50),

    transaction_amount NUMERIC(18,2) NOT NULL
        CHECK (transaction_amount > 0),

    transaction_direction VARCHAR(20),
    account_balance NUMERIC(18,2),
    credit_score INTEGER,
    credit_score_category VARCHAR(30),

    has_loan SMALLINT CHECK (has_loan IN (0, 1)),
    loan_type VARCHAR(50),
    emi_amount NUMERIC(18,2),
    transaction_status VARCHAR(30),
    kyc_status VARCHAR(30),

    is_fraud SMALLINT CHECK (is_fraud IN (0, 1)),

    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. ETL Audit Table

CREATE TABLE IF NOT EXISTS etl_audit_log (
    run_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pipeline_name VARCHAR(100),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    records_processed INTEGER,
    records_inserted INTEGER,
    records_skipped INTEGER,
    status VARCHAR(30),
    error_message TEXT
);

-- 10. Performance Indexes

CREATE INDEX IF NOT EXISTS idx_fact_date
ON fact_transactions(date_key);

CREATE INDEX IF NOT EXISTS idx_fact_customer
ON fact_transactions(customer_key);

CREATE INDEX IF NOT EXISTS idx_fact_location
ON fact_transactions(location_key);

CREATE INDEX IF NOT EXISTS idx_fact_fraud
ON fact_transactions(is_fraud)
WHERE is_fraud = 1;

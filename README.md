# FinFlow — Banking Transaction & Fraud Intelligence

An end-to-end data engineering project that processes 550,000 Indian banking transactions through an automated ETL pipeline, PostgreSQL data warehouse, and interactive Power BI dashboard.

## Project Overview

FinFlow demonstrates a batch data engineering workflow designed to transform raw banking transaction data into structured, analytics-ready information for financial analysis and fraud monitoring.

## Technology Stack

- Python 3.14
- PostgreSQL
- SQL
- Psycopg
- Power BI
- DAX
- VS Code
- pgAdmin 4

## Data Pipeline Architecture

```mermaid
flowchart TD
    A["Raw Banking CSV - 550,000 Records"] --> B["Python Data Extraction"]
    B --> C["Data Transformation and Validation"]
    C --> D["Cleaned CSV"]
    C --> E["Data Quality Report"]
    D --> F["PostgreSQL Staging Table"]
    F --> G["Incremental Loading"]
    G --> H["Star Schema Data Warehouse"]
    G --> I["ETL Audit Log"]
    H --> J["SQL Business Analytics"]
    J --> K["Power BI Dashboard"]
    L["Python Pipeline Orchestrator"] -.-> B
    L -.-> C
    L -.-> G
```

## Key Features

- Processing of 550,000 banking transactions across 20 source columns.
- Memory-efficient row-by-row CSV processing.
- Data cleaning, transformation and validation.
- Automated data quality reporting.
- Dimensional data modeling using a star schema.
- Bulk loading into PostgreSQL.
- Incremental data loading.
- Idempotent loading to prevent duplicate transactions.
- SQL indexing for query performance.
- ETL audit logging and execution-time monitoring.
- Sequential pipeline orchestration with error handling.
- Interactive financial and fraud analytics dashboard.

## Data Warehouse Design

The PostgreSQL warehouse consists of nine tables.

### Fact Table

- fact_transactions

### Dimension Tables

- dim_customer
- dim_date
- dim_location
- dim_merchant
- dim_channel
- dim_transaction_type

### Operational Tables

- staging_transactions
- etl_audit_log

## Project Results

| Metric | Result |
|---|---:|
| Source dataset size | 79.70 MB |
| Total transactions | 550,000 |
| Unique customers | 79,916 |
| Source columns | 20 |
| Data validation pass rate | 100% |
| Rejected records | 0 |
| Duplicate insertions during rerun | 0 |
| Unmatched transactions | 0 |
| Total transaction value | ₹1,644.89 crore |
| Fraudulent transactions | 4,873 |
| Fraud rate | 0.89% |

## Pipeline Performance

| Pipeline Stage | Execution Time |
|---|---:|
| Extraction | 2.69 seconds |
| Transformation | 13.78 seconds |
| Warehouse reloading | 21.67 seconds |
| End-to-end execution | 97.72 seconds |

End-to-end execution time includes manual database password entry and process overhead.

## Incremental Loading Test

The incremental loading mechanism was tested using a batch of 150 transactions.

- New transactions inserted: 50
- Existing transactions skipped: 100
- Unmatched transactions: 0

Test records were subsequently removed to restore the original warehouse dataset.

## Power BI Dashboard

The dashboard provides insights into:

- Total banking transactions
- Unique customers
- Total and average transaction value
- Fraudulent transactions and fraud rate
- Monthly transaction volume
- Fraud rate by banking channel
- Transaction success rate
- State-wise transaction value
- Fraud rate by credit score category
- Transaction type distribution

Interactive filters include year, state and banking channel.

## Running the Pipeline

After configuring PostgreSQL, creating the warehouse schema, installing dependencies and placing the source dataset in the data directory, execute:

```bash
python scripts/run_pipeline.py
```

The pipeline sequentially performs extraction, transformation and warehouse loading.

## Future Enhancements

- AWS S3 integration
- AWS Glue-based ETL processing
- Scheduled pipeline execution
- Cloud data warehousing
- Distributed data processing using PySpark

## Author

Sudhanshu Dalvi

M.Tech — VLSI & Embedded Systems

Data Engineering | Python | SQL | Power BI
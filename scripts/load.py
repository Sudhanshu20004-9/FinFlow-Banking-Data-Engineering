import sys
import psycopg
import time
from pathlib import Path
from datetime import datetime
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "data" / (
    sys.argv[1] if len(sys.argv) > 1
    else "cleaned_transactions.csv"
)
SQL_FILE = BASE_DIR / "sql" / "populate_warehouse.sql"

password = getpass("Enter PostgreSQL password: ")

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "finflow_warehouse",
    "user": "postgres",
    "password": password,
    "connect_timeout": 10
}

start_time = datetime.now()
timer = time.perf_counter()

records_processed = 0
records_inserted = 0
records_skipped = 0

print("\n" + "=" * 60)
print("FINFLOW - DATA LOADING")
print("=" * 60)

try:

    with psycopg.connect(**DB_CONFIG) as conn:

        with conn.cursor() as cur:

            # Clear staging table before loading
            print("\nPreparing staging table...")

            cur.execute("TRUNCATE TABLE staging_transactions;")

            # Bulk load CSV using PostgreSQL COPY
            print("Bulk loading cleaned CSV...")

            with open(CSV_FILE, "rb") as file:

                with cur.copy("""
                    COPY staging_transactions
                    FROM STDIN
                    WITH (FORMAT CSV, HEADER TRUE)
                """) as copy:

                    while chunk := file.read(1024 * 1024):
                        copy.write(chunk)

            # Count staging records
            cur.execute(
                "SELECT COUNT(*) FROM staging_transactions;"
            )

            records_processed = cur.fetchone()[0]

            print(f"Staging records: {records_processed:,}")

            # Count existing fact records
            cur.execute(
                "SELECT COUNT(*) FROM fact_transactions;"
            )

            before_count = cur.fetchone()[0]

            # Populate warehouse
            print("Populating dimension and fact tables...")

            sql_code = SQL_FILE.read_text(encoding="utf-8")

            cur.execute(sql_code)

            # Count fact records after loading
            cur.execute(
                "SELECT COUNT(*) FROM fact_transactions;"
            )

            after_count = cur.fetchone()[0]

            records_inserted = after_count - before_count
            records_skipped = records_processed - records_inserted

            # Verify that every staged transaction exists
            cur.execute("""
                SELECT COUNT(*)
                FROM staging_transactions s
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM fact_transactions f
                    WHERE f.transaction_id = s.transaction_id
                );
            """)

            unmatched = cur.fetchone()[0]

            if unmatched != 0:
                raise ValueError(
                    f"{unmatched} transactions missing from warehouse"
                )

            # Save successful audit log
            cur.execute("""
                INSERT INTO etl_audit_log (
                    pipeline_name,
                    start_time,
                    end_time,
                    records_processed,
                    records_inserted,
                    records_skipped,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s);
            """, (
                "FinFlow ETL",
                start_time,
                datetime.now(),
                records_processed,
                records_inserted,
                records_skipped,
                "SUCCESS"
            ))

        conn.commit()

    print("\nLOADING SUMMARY")
    print("-" * 60)

    print(f"Records processed: {records_processed:,}")
    print(f"New records inserted: {records_inserted:,}")
    print(f"Existing records skipped: {records_skipped:,}")
    print(f"Total warehouse records: {after_count:,}")
    print(f"Unmatched transactions: {unmatched:,}")

    print(
        f"Processing time: "
        f"{time.perf_counter() - timer:.2f} seconds"
    )

    print("\nWarehouse loaded successfully!")

except Exception as error:

    print(f"\nLoading failed: {error}")
    print("Uncommitted warehouse changes rolled back.")

    # Record failure using a separate transaction
    try:

        with psycopg.connect(**DB_CONFIG) as conn:

            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO etl_audit_log (
                        pipeline_name,
                        start_time,
                        end_time,
                        records_processed,
                        records_inserted,
                        records_skipped,
                        status,
                        error_message
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """, (
                    "FinFlow ETL",
                    start_time,
                    datetime.now(),
                    records_processed,
                    0,
                    0,
                    "FAILED",
                    str(error)
                ))

    except Exception as audit_error:

        print(f"Audit logging failed: {audit_error}")

    raise SystemExit(1)

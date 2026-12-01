
import csv
import time
import json
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "indian_banking_transactions.csv"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_transactions.csv"
REJECTED_FILE = BASE_DIR / "data" / "rejected_transactions.csv"
REPORT_FILE = BASE_DIR / "reports" / "data_quality_report.json"

start_time = time.perf_counter()

total_records = 0
valid_records = 0
rejected_records = 0

seen_ids = set()
error_counts = Counter()

print("=" * 60)
print("FINFLOW - DATA TRANSFORMATION")
print("=" * 60)


def validate_and_transform(row):

    # Remove unnecessary whitespace
    row = {
        key: value.strip() if value else ""
        for key, value in row.items()
    }

    if any(not value for value in row.values()):
        raise ValueError("Missing required value")

    # Validate transaction ID
    transaction_id = row["transaction_id"]

    if transaction_id in seen_ids:
        raise ValueError("Duplicate transaction ID")

    # Validate date and time
    date = datetime.strptime(
        row["transaction_date"], "%Y-%m-%d"
    )

    transaction_time = datetime.strptime(
        row["transaction_time"], "%H:%M"
    )

    # Validate financial values
    amount = Decimal(row["transaction_amount"])
    balance = Decimal(row["account_balance"])
    emi = Decimal(row["emi_amount"])

    if not all(v.is_finite() for v in (amount, balance, emi)):
        raise ValueError("Non-finite financial value")

    if amount <= 0:
        raise ValueError("Invalid transaction amount")

    if emi < 0:
        raise ValueError("Invalid EMI amount")

    # Validate credit score
    credit_score = int(row["credit_score"])

    if not 300 <= credit_score <= 900:
        raise ValueError("Invalid credit score")

    # Validate binary columns
    for column in ["has_loan", "is_fraud"]:
        if row[column] not in ("0", "1"):
            raise ValueError(f"Invalid {column} flag")

    # Validate transaction direction
    if row["transaction_direction"] not in ("Debit", "Credit"):
        raise ValueError("Invalid transaction direction")

    # Validate transaction hour
    hour = int(row["transaction_hour"])

    if hour != transaction_time.hour:
        raise ValueError("Inconsistent transaction hour")

    # Standardize financial values
    row["transaction_amount"] = f"{amount:.2f}"
    row["account_balance"] = f"{balance:.2f}"
    row["emi_amount"] = f"{emi:.2f}"

    # Standardize date
    row["transaction_date"] = date.strftime("%Y-%m-%d")

    # Feature engineering
    row["transaction_year"] = date.year
    row["transaction_month"] = date.month
    row["transaction_day"] = date.day
    row["day_of_week"] = date.strftime("%A")

    # Credit score classification
    if credit_score >= 750:
        row["credit_score_category"] = "Excellent"
    elif credit_score >= 650:
        row["credit_score_category"] = "Good"
    elif credit_score >= 550:
        row["credit_score_category"] = "Fair"
    else:
        row["credit_score_category"] = "Poor"

    seen_ids.add(transaction_id)

    return row


with open(INPUT_FILE, "r", encoding="utf-8-sig", newline="") as source, \
     open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as clean_file, \
     open(REJECTED_FILE, "w", encoding="utf-8", newline="") as rejected_file:

    reader = csv.DictReader(source)

    new_columns = [
        "transaction_year",
        "transaction_month",
        "transaction_day",
        "day_of_week",
        "credit_score_category"
    ]

    clean_writer = csv.DictWriter(
        clean_file,
        fieldnames=reader.fieldnames + new_columns
    )

    rejected_writer = csv.DictWriter(
        rejected_file,
        fieldnames=reader.fieldnames + ["rejection_reason"]
    )

    clean_writer.writeheader()
    rejected_writer.writeheader()

    for row in reader:

        total_records += 1

        try:
            transformed_row = validate_and_transform(row)
            clean_writer.writerow(transformed_row)
            valid_records += 1

        except (ValueError, InvalidOperation, TypeError) as error:

            rejected_records += 1
            error_counts[str(error)] += 1

            row["rejection_reason"] = str(error)
            rejected_writer.writerow(row)

        if total_records % 100000 == 0:
            print(f"Processed {total_records:,} records...")


processing_time = time.perf_counter() - start_time

quality_score = (
    valid_records / total_records * 100
    if total_records else 0
)

report = {
    "total_records": total_records,
    "valid_records": valid_records,
    "rejected_records": rejected_records,
    "validation_pass_rate": round(quality_score, 2),
    "processing_time_seconds": round(processing_time, 2),
    "rejection_reasons": dict(error_counts)
}

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=4)

print("\nTRANSFORMATION SUMMARY")
print("-" * 60)
print(f"Total records: {total_records:,}")
print(f"Valid records: {valid_records:,}")
print(f"Rejected records: {rejected_records:,}")
print(f"Validation pass rate: {quality_score:.2f}%")
print(f"Processing time: {processing_time:.2f} seconds")

print("\nREJECTION REASONS:")

for reason, count in error_counts.items():
    print(f"{reason}: {count:,}")

print("\nCleaned dataset saved successfully!")
print("Data quality report generated successfully!")


import csv
import time
from pathlib import Path

# Project and dataset paths
BASE_DIR = Path(__file__).resolve().parent.parent
FILE_PATH = BASE_DIR / "data" / "indian_banking_transactions.csv"

start_time = time.time()

print("=" * 60)
print("FINFLOW - DATA EXTRACTION")
print("=" * 60)

total_records = 0
missing_values = {}
sample_records = []

# Read dataset row by row
with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    columns = reader.fieldnames

    missing_values = {column: 0 for column in columns}

    for row in reader:
        total_records += 1

        # Store first five records
        if total_records <= 5:
            sample_records.append(row)

        # Identify missing values
        for column in columns:
            value = row.get(column)

            if value is None or not value.strip():
                missing_values[column] += 1

# Display dataset information
print(f"\nDataset: {FILE_PATH.name}")
print(f"Total records: {total_records:,}")
print(f"Total columns: {len(columns)}")
print(f"File size: {FILE_PATH.stat().st_size / 1_000_000:.2f} MB")

print("\nCOLUMN NAMES:")
for index, column in enumerate(columns, 1):
    print(f"{index}. {column}")

print("\nFIRST FIVE RECORDS:")
for record in sample_records:
    print(record)

print("\nMISSING VALUES:")
for column, count in missing_values.items():
    print(f"{column}: {count:,}")

print(f"\nProcessing time: {time.time() - start_time:.2f} seconds")
print("\nData extraction completed successfully!")

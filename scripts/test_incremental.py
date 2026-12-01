
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "cleaned_transactions.csv"
OUTPUT_FILE = BASE_DIR / "data" / "incremental_batch.csv"

with open(INPUT_FILE, "r", encoding="utf-8", newline="") as file:

    reader = csv.DictReader(file)
    columns = reader.fieldnames

    existing_records = []

    for index, row in enumerate(reader):

        if index == 100:
            break

        existing_records.append(row)

# Create 50 simulated new transactions
new_records = []

for index, row in enumerate(existing_records[:50], 1):

    new_row = row.copy()
    new_row["transaction_id"] = f"TEST_INC_{index:06d}"

    new_records.append(new_row)

# Combine existing and new transactions
batch = existing_records + new_records

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:

    writer = csv.DictWriter(file, fieldnames=columns)

    writer.writeheader()
    writer.writerows(batch)

print("=" * 50)
print("FINFLOW - INCREMENTAL BATCH TEST")
print("=" * 50)

print(f"Existing transactions: {len(existing_records)}")
print(f"New test transactions: {len(new_records)}")
print(f"Total batch records: {len(batch)}")

print("\nIncremental batch created successfully!")


import subprocess
import sys
import time
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = BASE_DIR / "scripts"

pipeline_steps = [
    ("Data Extraction", "extract.py"),
    ("Data Transformation", "transform.py"),
    ("Warehouse Loading", "load.py")
]

start_time = time.time()

print("=" * 60)
print("FINFLOW - AUTOMATED ETL PIPELINE")
print("=" * 60)
print(f"Started at: {datetime.now():%Y-%m-%d %H:%M:%S}")

for step_name, script_name in pipeline_steps:

    print(f"\nStarting: {step_name}")
    print("-" * 60)

    try:
        subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / script_name)],
            cwd=BASE_DIR,
            check=True
        )

        print(f"\n{step_name}: SUCCESS")

    except subprocess.CalledProcessError as error:
        print(f"\n{step_name}: FAILED")
        print(f"Error code: {error.returncode}")
        print("Pipeline terminated.")
        sys.exit(1)

elapsed_time = time.time() - start_time

print("\n" + "=" * 60)
print("PIPELINE EXECUTION SUMMARY")
print("=" * 60)
print("Pipeline status: SUCCESS")
print(f"Steps completed: {len(pipeline_steps)}")
print(f"Total execution time: {elapsed_time:.2f} seconds")
print(f"Completed at: {datetime.now():%Y-%m-%d %H:%M:%S}")
print("=" * 60)

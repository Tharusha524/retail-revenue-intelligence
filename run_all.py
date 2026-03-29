"""
run_all.py — Master Coordination Script
Runs the entire Retail Revenue Intelligence pipeline in the correct sequence.
"""

import subprocess
import sys
import os
import time

# Script sequence in dependency order
SCRIPTS = [
    "data/generate_data.py",
    "python/01_data_cleaning.py",
    "python/02_eda.py",
    "python/03_root_cause_analysis.py",
    "python/04_cohort_analysis.py",
    "python/05_regression_analysis.py",
    "python/06_forecasting.py",
    "python/07_business_case.py",
    "python/generate_validation_xlsx.py"
]

def run_script(script_path):
    print(f"\n>>> Running {script_path}...", flush=True)
    start_time = time.time()
    
    # Use the same python interpreter as the one running this script
    result = subprocess.run([sys.executable, script_path], capture_output=False)
    
    duration = time.time() - start_time
    if result.returncode == 0:
        print(f"✅ Completed {script_path} in {duration:.2f}s")
        return True
    else:
        print(f"❌ Failed {script_path} with exit code {result.returncode}")
        return False

def main():
    print("="*60)
    print("RETAIL REVENUE INTELLIGENCE — FULL PIPELINE EXECUTION")
    print("="*60)
    
    # Create required directories
    os.makedirs("python/charts", exist_ok=True)
    os.makedirs("data/cleaned", exist_ok=True)
    os.makedirs("excel", exist_ok=True)
    
    total_start = time.time()
    success_count = 0
    
    for script in SCRIPTS:
        if run_script(script):
            success_count += 1
        else:
            print("\nCritical failure in pipeline. Stopping.")
            break
            
    total_duration = time.time() - total_start
    
    print("\n" + "="*60)
    if success_count == len(SCRIPTS):
        print("PIPELINE COMPLETE: All modules executed successfully.")
    else:
        print(f"PIPELINE PARTIAL: {success_count}/{len(SCRIPTS)} modules succeeded.")
    print(f"Total time: {total_duration:.2f}s")
    print("="*60)
    print("\nView results in:")
    print("  - Charts: python/charts/")
    print("  - Cleaned Data: data/cleaned/")
    print("  - Validation: excel/initial_validation.xlsx")
    print("  - Power BI Guide: dashboard/README_powerbi.md")

if __name__ == "__main__":
    main()

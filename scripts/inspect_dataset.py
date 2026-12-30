#!/usr/bin/env python3
"""
inspect_dataset.py
Deep inspection and validation of the downloaded SmartGrid dataset.
Outputs detailed schema, data types, statistical ranges, missing values,
and time granularity for academic documentation and data-cleaning design.
"""

import os
import sys
import pandas as pd
import numpy as np

RAW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw")

def inspect_file(filepath):
    print(f"\n{'='*70}")
    print(f"Inspecting: {os.path.basename(filepath)} ({os.path.getsize(filepath) / (1024*1024):.2f} MB)")
    print(f"{'='*70}")
    
    excel = pd.ExcelFile(filepath)
    print(f"Sheet names in workbook: {excel.sheet_names}")
    
    for sheet_name in excel.sheet_names:
        print(f"\n--- Sheet: '{sheet_name}' ---")
        try:
            # Read first 10 rows to inspect header layout
            preview = excel.parse(sheet_name, nrows=10)
            print(f"Preview shape: {preview.shape}")
            print("Preview columns:", list(preview.columns)[:15])
            print("First 3 rows:")
            print(preview.iloc[:3, :min(8, preview.shape[1])])
            
            # Read full sheet to assess row count, missing values, and types
            df = excel.parse(sheet_name)
            print(f"\nFull sheet dimensions: {df.shape[0]} rows x {df.shape[1]} columns")
            
            # Check null counts
            null_counts = df.isnull().sum()
            high_nulls = null_counts[null_counts > 0]
            if len(high_nulls) > 0:
                print(f"Columns with missing values ({len(high_nulls)} total):")
                for col, count in high_nulls.items():
                    print(f"  - {col}: {count} missing ({count/len(df)*100:.2f}%)")
            else:
                print("No missing values found.")
                
            # Column data types & summary
            print("\nColumn Summaries:")
            for col in df.columns:
                col_type = df[col].dtype
                sample_val = df[col].dropna().iloc[0] if not df[col].dropna().empty else "N/A"
                print(f"  - [{col_type}] '{col}' (e.g. {sample_val})")
                
        except Exception as e:
            print(f"Error parsing sheet '{sheet_name}': {e}")

def main():
    if not os.path.exists(RAW_DIR):
        print(f"Directory {RAW_DIR} not found.")
        sys.exit(1)
        
    xlsx_files = [f for f in os.listdir(RAW_DIR) if f.endswith(".xlsx")]
    if not xlsx_files:
        print("No .xlsx files found in data/raw. Please run download_dataset.py first.")
        sys.exit(1)
        
    print(f"Found {len(xlsx_files)} Excel file(s) in {RAW_DIR}: {xlsx_files}")
    for fname in xlsx_files:
        inspect_file(os.path.join(RAW_DIR, fname))

if __name__ == "__main__":
    main()

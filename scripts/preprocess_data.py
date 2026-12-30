#!/usr/bin/env python3
"""
preprocess_data.py
High-performance vectorized preprocessing and standardization of raw
SCADA/PMU electricity grid datasets into structured CSV format for Hadoop MapReduce.
"""

import os
import sys
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")

def clean_scada_file(filepath):
    print(f"Processing SCADA file: {os.path.basename(filepath)}...")
    excel = pd.ExcelFile(filepath)
    if "Sheet1" not in excel.sheet_names:
        return None
        
    df = excel.parse("Sheet1")
    if len(df) < 2:
        return None
        
    headers = df.iloc[0].to_dict()
    data_df = df.iloc[1:].copy()
    
    col_time = "Time"
    col_thermal = None
    col_hydro = None
    col_gas = None
    col_nuclear = None
    col_wind = None
    col_solar = None
    col_demand = None
    
    for c, desc in headers.items():
        desc_str = str(desc).upper()
        if "THM_ONLY" in desc_str:
            col_thermal = c
        elif "NLDC_HYD" in desc_str:
            col_hydro = c
        elif "NLDC_GAS" in desc_str:
            col_gas = c
        elif "NLDC_NPC" in desc_str:
            col_nuclear = c
        elif "ALL_INDIA_WIND" in desc_str or "WIND" in desc_str:
            col_wind = c
        elif "ALL_IND_SOLAR" in desc_str:
            col_solar = c
        elif "NLDC_DEMAND" in desc_str or "DEMAND" in desc_str:
            col_demand = c
            
    if col_demand is None and "SCADA/ANALOG/044MQ067/0" in data_df.columns:
        col_demand = "SCADA/ANALOG/044MQ067/0"
    if col_solar is None and "SCADA/ANALOG/044MQ206/0" in data_df.columns:
        col_solar = "SCADA/ANALOG/044MQ206/0"
    if col_wind is None and "SCADA/ANALOG/044MQ070/0" in data_df.columns:
        col_wind = "SCADA/ANALOG/044MQ070/0"

    ts = pd.to_datetime(data_df[col_time], errors='coerce')
    valid_mask = ts.notna()
    data_df = data_df[valid_mask].copy()
    ts = ts[valid_mask]

    def col_to_numeric(col):
        if col and col in data_df.columns:
            return pd.to_numeric(data_df[col], errors='coerce').fillna(0.0).clip(lower=0.0)
        return pd.Series(0.0, index=data_df.index)

    demand = col_to_numeric(col_demand)
    solar = col_to_numeric(col_solar)
    wind = col_to_numeric(col_wind)
    hydro = col_to_numeric(col_hydro)
    thermal = col_to_numeric(col_thermal)
    nuclear = col_to_numeric(col_nuclear)
    gas = col_to_numeric(col_gas)
    
    total_gen = thermal + hydro + gas + nuclear + wind + solar
    # If demand was zero or unrecorded, use total generation
    demand = np.where(demand > 0.0, demand, total_gen)

    # Filter out rows where demand is still 0
    pos_mask = demand > 0.0
    
    res = pd.DataFrame({
        "timestamp": ts[pos_mask].dt.strftime("%Y-%m-%d %H:%M:%S"),
        "year": ts[pos_mask].dt.year,
        "month": ts[pos_mask].dt.month,
        "day": ts[pos_mask].dt.day,
        "hour": ts[pos_mask].dt.hour,
        "minute": ts[pos_mask].dt.minute,
        "region": "National_NLDC",
        "demand_mw": np.round(demand[pos_mask], 2),
        "solar_mw": np.round(solar[pos_mask], 2),
        "wind_mw": np.round(wind[pos_mask], 2),
        "hydro_mw": np.round(hydro[pos_mask], 2),
        "thermal_mw": np.round(thermal[pos_mask], 2),
        "nuclear_mw": np.round(nuclear[pos_mask], 2),
        "total_gen_mw": np.round(total_gen[pos_mask], 2)
    })
    print(f"  Extracted {len(res)} valid records from {os.path.basename(filepath)}")
    return res

def clean_report_file(filepath):
    print(f"Processing Report file: {os.path.basename(filepath)}...")
    excel = pd.ExcelFile(filepath)
    sheet_name = "Report" if "Report" in excel.sheet_names else excel.sheet_names[0]
    df = excel.parse(sheet_name)
    
    ts = pd.to_datetime(df["Timestamp"], dayfirst=True, errors='coerce')
    valid_mask = ts.notna()
    df = df[valid_mask].copy()
    ts = ts[valid_mask]
    
    demand = pd.to_numeric(df.get("Demand (MW)"), errors='coerce').fillna(0.0).clip(lower=0.0)
    solar = pd.to_numeric(df.get("Solar (MW)"), errors='coerce').fillna(0.0).clip(lower=0.0)
    wind = pd.to_numeric(df.get("Wind (MW)"), errors='coerce').fillna(0.0).clip(lower=0.0)
    total_gen = pd.to_numeric(df.get("Total Generation (MW)"), errors='coerce').fillna(0.0).clip(lower=0.0)
    
    pos_mask = demand > 0.0
    res = pd.DataFrame({
        "timestamp": ts[pos_mask].dt.strftime("%Y-%m-%d %H:%M:%S"),
        "year": ts[pos_mask].dt.year,
        "month": ts[pos_mask].dt.month,
        "day": ts[pos_mask].dt.day,
        "hour": ts[pos_mask].dt.hour,
        "minute": ts[pos_mask].dt.minute,
        "region": "National_NLDC",
        "demand_mw": np.round(demand[pos_mask], 2),
        "solar_mw": np.round(solar[pos_mask], 2),
        "wind_mw": np.round(wind[pos_mask], 2),
        "hydro_mw": 0.0,
        "thermal_mw": 0.0,
        "nuclear_mw": 0.0,
        "total_gen_mw": np.round(total_gen[pos_mask], 2)
    })
    print(f"  Extracted {len(res)} valid records from {os.path.basename(filepath)}")
    return res

def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    frames = []
    
    xlsx_files = [os.path.join(RAW_DIR, f) for f in os.listdir(RAW_DIR) if f.endswith(".xlsx")]
    if not xlsx_files:
        print("No raw .xlsx files found to preprocess!")
        sys.exit(1)
        
    for fpath in sorted(xlsx_files):
        fname = os.path.basename(fpath)
        if "January 2024" in fname:
            f_df = clean_report_file(fpath)
        else:
            f_df = clean_scada_file(fpath)
        if f_df is not None and not f_df.empty:
            frames.append(f_df)
            
    if not frames:
        print("No valid records extracted!")
        sys.exit(1)
        
    full_df = pd.concat(frames, ignore_index=True)
    before_dedup = len(full_df)
    full_df.drop_duplicates(subset=["timestamp", "region"], inplace=True)
    full_df.sort_values(by=["timestamp", "region"], inplace=True)
    print(f"\nDeduplication: {before_dedup} -> {len(full_df)} records ({before_dedup - len(full_df)} duplicates removed)")
    
    out_csv = os.path.join(PROCESSED_DIR, "smartgrid_cleaned_data.csv")
    full_df.to_csv(out_csv, index=False)
    print(f"Saved full cleaned dataset to: {out_csv}")
    print(f"Dataset Size: {os.path.getsize(out_csv) / (1024*1024):.2f} MB")
    print(f"Total Rows: {len(full_df)}")
    print(f"Time Range: {full_df['timestamp'].min()} to {full_df['timestamp'].max()}")
    print(f"Demand Range: {full_df['demand_mw'].min()} MW to {full_df['demand_mw'].max()} MW (Mean: {full_df['demand_mw'].mean():.2f} MW)")
    print(f"Solar Range: {full_df['solar_mw'].min()} MW to {full_df['solar_mw'].max()} MW (Mean: {full_df['solar_mw'].mean():.2f} MW)")
    print(f"Wind Range: {full_df['wind_mw'].min()} MW to {full_df['wind_mw'].max()} MW (Mean: {full_df['wind_mw'].mean():.2f} MW)")

    # Create deterministic, hand-verifiable sample dataset for Phase 5 verification
    sample_df = full_df.iloc[:24].copy()
    sample_csv = os.path.join(PROCESSED_DIR, "sample_smartgrid_test.csv")
    sample_df.to_csv(sample_csv, index=False)
    print(f"Saved hand-verifiable sample dataset (24 rows) to: {sample_csv}")

if __name__ == "__main__":
    main()

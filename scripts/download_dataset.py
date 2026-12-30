#!/usr/bin/env python3
"""
download_dataset.py
Downloads the Electricity Demand, Solar and Wind Generation Data of India
from Mendeley Data (dataset ID: y58jknpgs8, Version 2)
"""

import os
import sys
import json
import urllib.request
import time

DATASET_API_URL = "https://data.mendeley.com/public-api/datasets/y58jknpgs8"
RAW_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "raw")

def download_file(url, target_path, filename):
    print(f"Downloading {filename}...")
    headers = {"User-Agent": "Mozilla/5.0"}
    req = urllib.request.Request(url, headers=headers)
    
    start_time = time.time()
    with urllib.request.urlopen(req) as resp, open(target_path, "wb") as out_file:
        total_size = int(resp.info().get("Content-Length", 0))
        downloaded = 0
        chunk_size = 1024 * 1024  # 1MB chunks
        
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out_file.write(chunk)
            downloaded += len(chunk)
            if total_size > 0:
                percent = downloaded / total_size * 100
                sys.stdout.write(f"\r  -> {percent:.1f}% ({downloaded / (1024*1024):.2f} MB / {total_size / (1024*1024):.2f} MB)")
                sys.stdout.flush()
        print(f"\n  Done in {time.time() - start_time:.2f}s ({os.path.getsize(target_path)} bytes)")

def main():
    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    print(f"Querying Mendeley API: {DATASET_API_URL}")
    req = urllib.request.Request(DATASET_API_URL, headers={"User-Agent": "Mozilla/5.0"})
    
    try:
        with urllib.request.urlopen(req) as response:
            metadata = json.loads(response.read().decode("utf-8"))
    except Exception as e:
        print(f"Error fetching dataset metadata: {e}")
        sys.exit(1)
        
    print(f"Dataset Title: {metadata.get('name')}")
    print(f"DOI: {metadata.get('doi')}")
    print(f"Version: {metadata.get('version')}")
    
    files = metadata.get("files", [])
    print(f"Total files available: {len(files)}")
    
    # Save metadata JSON for reproducibility and academic documentation
    meta_path = os.path.join(RAW_DATA_DIR, "mendeley_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved dataset metadata to {meta_path}")

    # Allow downloading specific files or all
    # By default, download several 2021-2022 monthly files (~1.5MB each) to quickly inspect schema,
    # or pass --all to download all files.
    download_all = "--all" in sys.argv
    files_to_download = files if download_all else files[:3] # Download first 3 to inspect immediately
    
    for item in files_to_download:
        filename = item.get("filename")
        download_url = item.get("content_details", {}).get("download_url")
        if not download_url:
            print(f"Skipping {filename}: no download URL")
            continue
            
        target_path = os.path.join(RAW_DATA_DIR, filename)
        if os.path.exists(target_path) and os.path.getsize(target_path) > 0:
            print(f"File already exists: {filename} ({os.path.getsize(target_path)} bytes). Skipping download.")
            continue
            
        download_file(download_url, target_path, filename)

if __name__ == "__main__":
    main()

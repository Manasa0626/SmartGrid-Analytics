#!/bin/bash
# setup_hdfs.sh
# Verifies Hadoop daemons, creates HDFS directory structure, and uploads processed datasets.

set -e

echo "=========================================================="
echo "  HADOOP HDFS ENVIRONMENT AND INGESTION SETUP"
echo "=========================================================="

HADOOP_BIN="/home/praveen/hadoop/bin"
HDFS="$HADOOP_BIN/hdfs"

# 1. Verify daemons
echo "[1/4] Verifying active Hadoop daemons..."
jps

# 2. Test HDFS write capability & create directories
echo "[2/4] Initializing HDFS directories (/smartgrid/input, /smartgrid/output)..."
$HDFS dfs -mkdir -p /smartgrid/input
$HDFS dfs -mkdir -p /smartgrid/output

# 3. Upload datasets
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SAMPLE_CSV="$BASE_DIR/data/processed/sample_smartgrid_test.csv"
FULL_CSV="$BASE_DIR/data/processed/smartgrid_cleaned_data.csv"

echo "[3/4] Uploading datasets to HDFS..."
if [ -f "$SAMPLE_CSV" ]; then
    echo "  - Uploading sample_smartgrid_test.csv to HDFS /smartgrid/input/sample/"
    $HDFS dfs -mkdir -p /smartgrid/input/sample
    $HDFS dfs -put -f "$SAMPLE_CSV" /smartgrid/input/sample/
fi

if [ -f "$FULL_CSV" ]; then
    echo "  - Uploading smartgrid_cleaned_data.csv to HDFS /smartgrid/input/full/"
    $HDFS dfs -mkdir -p /smartgrid/input/full
    $HDFS dfs -put -f "$FULL_CSV" /smartgrid/input/full/
fi

# 4. Confirm HDFS files
echo "[4/4] Verifying uploaded files in HDFS:"
$HDFS dfs -ls -R /smartgrid/input

echo "=========================================================="
echo "  HDFS SETUP COMPLETED SUCCESSFULLY"
echo "=========================================================="

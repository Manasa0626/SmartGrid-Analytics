#!/bin/bash
# run_mapreduce.sh
# Executes all 5 Java Hadoop MapReduce analytics jobs on HDFS and extracts results locally.

set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HADOOP_BIN="/home/praveen/hadoop/bin"
JAR_PATH="$BASE_DIR/target/smartgrid-analytics-1.0.0.jar"
LOCAL_OUT="$BASE_DIR/output"

echo "=========================================================="
echo "  EXECUTING SMARTGRID HADOOP MAPREDUCE ANALYTICS SUITE"
echo "=========================================================="

if [ ! -f "$JAR_PATH" ]; then
    echo "Building JAR with Maven..."
    mvn -f "$BASE_DIR/pom.xml" package -DskipTests
fi

# Step 1: Verification Run on Hand-Verifiable Sample Dataset
echo "----------------------------------------------------------"
echo "STEP 1: Executing MapReduce on Sample Dataset (/smartgrid/input/sample)..."
echo "----------------------------------------------------------"
$HADOOP_BIN/hadoop jar "$JAR_PATH" all /smartgrid/input/sample/sample_smartgrid_test.csv /smartgrid/output_sample

# Step 2: Full Analytics Run on Cleaned Dataset
echo "----------------------------------------------------------"
echo "STEP 2: Executing MapReduce on Full Dataset (/smartgrid/input/full)..."
echo "----------------------------------------------------------"
$HADOOP_BIN/hadoop jar "$JAR_PATH" all /smartgrid/input/full/smartgrid_cleaned_data.csv /smartgrid/output

# Step 3: Retrieve outputs from HDFS to local project folder
echo "----------------------------------------------------------"
echo "STEP 3: Retrieving MapReduce Results from HDFS to $LOCAL_OUT..."
echo "----------------------------------------------------------"
mkdir -p "$LOCAL_OUT"
rm -rf "$LOCAL_OUT"/*

$HADOOP_BIN/hdfs dfs -get /smartgrid/output/job1_hourly_demand "$LOCAL_OUT/"
$HADOOP_BIN/hdfs dfs -get /smartgrid/output/job2_peak_demand "$LOCAL_OUT/"
$HADOOP_BIN/hdfs dfs -get /smartgrid/output/job3_renewable_generation "$LOCAL_OUT/"
$HADOOP_BIN/hdfs dfs -get /smartgrid/output/job4_demand_vs_renewable "$LOCAL_OUT/"
$HADOOP_BIN/hdfs dfs -get /smartgrid/output/job5_monthly_trends "$LOCAL_OUT/"

echo "=========================================================="
echo "  MAPREDUCE EXECUTION COMPLETED SUCCESSFULLY"
echo "  Outputs retrieved to: $LOCAL_OUT"
echo "=========================================================="
ls -la "$LOCAL_OUT"

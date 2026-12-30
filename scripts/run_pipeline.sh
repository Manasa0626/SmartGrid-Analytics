#!/bin/bash
# run_pipeline.sh
# Master End-to-End Orchestrator for SmartGrid Analytics project.
# Executes: Build -> Tests -> Preprocessing -> HDFS Ingestion -> MapReduce Execution -> Chart Generation

set -e

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

echo "=========================================================================="
echo "  STARTING COMPLETE END-TO-END SMARTGRID ANALYTICS PIPELINE"
echo "=========================================================================="

echo -e "\n[PHASE 1/5] Running Automated Unit Tests..."
mvn test

echo -e "\n[PHASE 2/5] Compiling and Packaging Runnable JAR..."
mvn package -DskipTests

echo -e "\n[PHASE 3/5] Standardizing & Preprocessing Grid Datasets..."
python3 scripts/preprocess_data.py

echo -e "\n[PHASE 4/5] Uploading Datasets to Apache Hadoop HDFS..."
bash scripts/setup_hdfs.sh

echo -e "\n[PHASE 5/5] Executing 5 Hadoop MapReduce Jobs on Cluster..."
bash scripts/run_mapreduce.sh

echo -e "\nGenerating Analytical Charts from Actual Hadoop Outputs..."
python3 scripts/generate_charts.py

echo -e "\n=========================================================================="
echo "  PIPELINE EXECUTION FINISHED SUCCESSFULLY!"
echo "  - Hadoop Results:  $BASE_DIR/output"
echo "  - Visual Charts:   $BASE_DIR/charts"
echo "  - Launch UI:       bash scripts/launch_dashboard.sh"
echo "=========================================================================="

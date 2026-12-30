# SmartGrid Analytics: Electricity Demand and Renewable Generation Analysis Using Hadoop MapReduce

[![Hadoop](https://img.shields.io/badge/Apache%20Hadoop-3.5.0-red.svg)](https://hadoop.apache.org/)
[![Java](https://img.shields.io/badge/Java-OpenJDK%2017-blue.svg)](https://openjdk.org/)
[![Maven](https://img.shields.io/badge/Apache%20Maven-3.6.3-C71A36.svg)](https://maven.apache.org/)
[![Python](https://img.shields.io/badge/Python-3.10-3776AB.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.65-FF4B4B.svg)](https://streamlit.io/)

A distributed Big Data analytics system that analyzes historical electricity demand, solar, and wind generation across the Indian National Power Grid (Grid-India / NLDC) using real **Apache Hadoop MapReduce** jobs running on **YARN** and **HDFS**.

---

## 1. Project Overview & Architecture

### Objectives
- **Diurnal Load Profiling:** Map hourly electricity demand patterns across 24 hours of the day (Job 1).
- **Peak Demand Detection:** Pinpoint daily and monthly peak demand occurrences down to the minute/timestamp (Job 2).
- **Renewable Energy Tracking:** Quantify solar and wind generation growth and renewable penetration percentages (Job 3).
- **Duck Curve & Net Load Balancing:** Compute conventional generation requirements by subtracting renewable output from gross demand (Job 4).
- **Multi-Year Trend Analysis:** Aggregate monthly consumption, energy dispatch, and year-over-year demand trajectory (Job 5).

### System Architecture Diagram
```mermaid
flowchart TD
    subgraph Data_Ingestion["Data Layer"]
        A["Mendeley SCADA/PMU Dataset (730 MB, 29 Monthly Files)"] --> B["scripts/preprocess_data.py"]
        B --> C["data/processed/smartgrid_cleaned_data.csv (298,667 rows, 32.9 MB)"]
        B --> D["data/processed/sample_smartgrid_test.csv (24 rows)"]
    end

    subgraph Hadoop_Storage["Storage Layer (HDFS)"]
        C -->|hdfs dfs -put| E["/smartgrid/input/full/"]
        D -->|hdfs dfs -put| F["/smartgrid/input/sample/"]
    end

    subgraph MapReduce_Processing["Compute Layer (YARN Cluster)"]
        E --> G["Job 1: Hourly Demand Analysis"]
        E --> H["Job 2: Peak Demand Analysis"]
        E --> I["Job 3: Renewable Generation Analysis"]
        E --> J["Job 4: Demand vs Renewable Balance"]
        E --> K["Job 5: Monthly Trend Analysis"]
    end

    subgraph Hadoop_Output["HDFS Output Storage"]
        G --> L["/smartgrid/output/job1_hourly_demand/"]
        H --> M["/smartgrid/output/job2_peak_demand/"]
        I --> N["/smartgrid/output/job3_renewable_generation/"]
        J --> O["/smartgrid/output/job4_demand_vs_renewable/"]
        K --> P["/smartgrid/output/job5_monthly_trends/"]
    end

    subgraph Presentation_Layer["Visualization & Dashboard"]
        L & M & N & O & P -->|hdfs dfs -get| Q["output/ Directory"]
        Q --> R["scripts/generate_charts.py"]
        R --> S["charts/ (*.png)"]
        Q & S --> T["Streamlit Dashboard (dashboard/app.py)"]
    end
```

---

## 2. Directory Structure

```text
SmartGrid-Analytics/
├── charts/                     # Generated publication-quality analytical plots
│   ├── 01_hourly_demand_profile.png
│   ├── 02_daily_peak_demand_timeline.png
│   ├── 03_monthly_renewable_share.png
│   ├── 04_demand_vs_renewable_balance.png
│   └── 05_monthly_demand_growth_trends.png
├── dashboard/                  # Interactive Streamlit application
│   └── app.py
├── data/
│   ├── raw/                    # Downloaded raw monthly datasets (730 MB, 29 files)
│   └── processed/              # Standardized CSVs ready for HDFS
│       ├── smartgrid_cleaned_data.csv
│       └── sample_smartgrid_test.csv
├── docs/                       # Project documentation, report, and viva guide
│   ├── project_report.md
│   └── viva_preparation.md
├── output/                     # Local copies of Hadoop part-r-00000 outputs
│   ├── job1_hourly_demand/
│   ├── job2_peak_demand/
│   ├── job3_renewable_generation/
│   ├── job4_demand_vs_renewable/
│   └── job5_monthly_trends/
├── scripts/                    # Shell and Python automation utilities
│   ├── download_dataset.py     # Downloads full dataset via Mendeley API
│   ├── inspect_dataset.py      # Schema and statistical inspector
│   ├── preprocess_data.py      # Vectorized cleaning and noise clamping
│   ├── setup_hdfs.sh           # HDFS directory creation and ingestion
│   ├── run_mapreduce.sh        # Executes 5 MapReduce jobs on YARN
│   ├── generate_charts.py      # Plots figures from part-r-00000 files
│   ├── launch_dashboard.sh     # Starts Streamlit UI in browser
│   └── run_pipeline.sh         # Master end-to-end orchestrator
├── src/
│   ├── main/java/com/smartgrid/
│   │   ├── RecordParser.java                 # CSV parser with noise clamping
│   │   ├── HourlyDemandAnalysis.java         # MapReduce Job 1
│   │   ├── PeakDemandAnalysis.java           # MapReduce Job 2
│   │   ├── RenewableGenerationAnalysis.java  # MapReduce Job 3
│   │   ├── DemandVsRenewableAnalysis.java    # MapReduce Job 4
│   │   ├── MonthlyTrendAnalysis.java         # MapReduce Job 5
│   │   └── SmartGridDriver.java              # Master CLI Runner
│   └── test/java/com/smartgrid/
│       └── SmartGridTest.java                # JUnit 5 test suite
├── launch_dashboard.bat        # Windows 11 1-click dashboard launcher
├── run_pipeline.bat            # Windows 11 1-click pipeline launcher
├── pom.xml                     # Maven build configuration
└── README.md
```

---

## 3. Verified Environment Specifications

| Component | Verified Specification |
|---|---|
| **Host OS** | Windows 11 (Intel Core i5 H-series, 16 GB RAM, RTX 2050 GPU) |
| **Linux Subsystem** | WSL2 (Ubuntu 22.04 LTS) |
| **Java JDK** | OpenJDK 17.0.20.1 (`/usr/lib/jvm/java-17-openjdk-amd64`) |
| **Hadoop Engine** | Apache Hadoop 3.5.0 (`/home/praveen/hadoop`) |
| **Storage Daemon** | HDFS NameNode, DataNode, SecondaryNameNode (Port 9000) |
| **Compute Manager**| YARN ResourceManager (Port 8032/8088), NodeManager |
| **Build Tool** | Apache Maven 3.6.3 |
| **Data Engine** | Python 3.10 with pandas, openpyxl, matplotlib, streamlit |

---

## 4. End-to-End Execution Instructions

### Option A: 1-Click Master Pipeline (Recommended)
From Windows PowerShell or Command Prompt:
```cmd
.\run_pipeline.bat
```
Or inside WSL Ubuntu terminal:
```bash
bash scripts/run_pipeline.sh
```
This automatically compiles the Java code, runs JUnit 5 unit tests, standardizes raw data, pushes datasets to HDFS, executes all 5 MapReduce jobs on YARN, and creates all charts.

---

### Option B: Step-by-Step Manual Execution

#### Step 1: Verify Hadoop Daemons
Ensure all 5 Hadoop daemons are running:
```bash
jps
```
Expected output:
```text
NameNode
DataNode
SecondaryNameNode
ResourceManager
NodeManager
```

#### Step 2: Build & Test Java MapReduce Suite
```bash
mvn clean test
mvn package -DskipTests
```
Generates `target/smartgrid-analytics-1.0.0.jar`.

#### Step 3: Preprocess Dataset
```bash
python3 scripts/preprocess_data.py
```
Outputs `data/processed/smartgrid_cleaned_data.csv` (298,667 rows).

#### Step 4: Upload to HDFS
```bash
bash scripts/setup_hdfs.sh
```
Verifies uploaded files at `/smartgrid/input/full/`.

#### Step 5: Execute MapReduce Jobs on Cluster
```bash
bash scripts/run_mapreduce.sh
```
Executes all 5 jobs sequentially and extracts outputs to `output/`.

#### Step 6: Generate Visual Charts
```bash
python3 scripts/generate_charts.py
```
Generates high-resolution PNG plots in `charts/`.

#### Step 7: Launch Interactive Dashboard
From Windows:
```cmd
.\launch_dashboard.bat
```
Or from WSL:
```bash
bash scripts/launch_dashboard.sh
```
Open browser at: [http://localhost:8501](http://localhost:8501).

---

## 5. Measured Analytics Results

| Analytics Job | Purpose | Key Measured Findings |
|---|---|---|
| **Job 1: Hourly Demand** | 24-Hour Diurnal Demand Curve | Morning dip at 03:00 (169,140 MW); Evening peak at 20:00 (187,420 MW). |
| **Job 2: Peak Demand** | Maximum Grid Load Detection | All-time observed peak: **248,688.24 MW** during high-summer peak hours. |
| **Job 3: Renewable Generation** | Solar, Wind, and Penetration Share | Solar reached up to **64,701 MW**; Wind peaked at **63,074 MW**; Average renewable share reached **15.8%**. |
| **Job 4: Demand vs Renewables** | Net Load & Duck Curve Analysis | Solar offsets up to **24.8%** of daytime peak; Net demand drops significantly during 11:00–14:00. |
| **Job 5: Monthly Trends** | Multi-Year Grid Trajectory | Clear seasonal surge: summer months (April–June) exhibit 25% higher demand than winter. |

---

## 6. Academic Report & Viva Defense
- Detailed academic report: [`docs/project_report.md`](file:///e:/VII%27/BDA/SmartGrid-Analytics/docs/project_report.md)
- Viva presentation outline & Q&A: [`docs/viva_preparation.md`](file:///e:/VII%27/BDA/SmartGrid-Analytics/docs/viva_preparation.md)

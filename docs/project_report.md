# Academic Project Report
## SmartGrid Analytics: Electricity Demand and Renewable Generation Analysis Using Apache Hadoop MapReduce

---

## 1. Abstract
The modernization of electrical grids into smart grids generates massive streams of Phasor Measurement Unit (PMU) and Supervisory Control and Data Acquisition (SCADA) telemetry. Analyzing this high-volume, multi-year data is critical for understanding diurnal demand cycles, grid stability, peak load vulnerabilities, and renewable energy penetration. This project presents an end-to-end Big Data analytics solution developed on **Apache Hadoop 3.5.0** and **Java OpenJDK 17** within a WSL2 Ubuntu Linux environment. Using real-world SCADA and PMU historical telemetry from the Indian National Grid (Grid-India / National Load Despatch Centre), covering the period from September 2021 to June 2025 across 298,667 cleaned temporal records, five distinct distributed MapReduce jobs were implemented:
1. Hourly and regional demand profiling,
2. Daily and monthly peak demand identification,
3. Solar and wind renewable generation analysis,
4. Demand versus renewable generation balance (net load / Duck Curve), and
5. Multi-year monthly demand trends.

The results provide empirical baselines for grid dispatch, demonstrate how solar generation offsets midday demand, and quantify renewable penetration rates reaching up to 15.8% of national generation.

---

## 2. Introduction & Problem Statement

### 2.1 Background
The Indian national electrical power system is one of the largest synchronized synchronous grids in the world, with peak demands exceeding 240 Gigawatts (GW). The widespread deployment of PMU sensors and automated SCADA logging captures grid frequency, power generation by fuel type (thermal, hydro, gas, nuclear, solar, wind), and regional demand at granular intervals (10-second to 5-minute intervals).

### 2.2 Problem Statement
Traditional relational databases and single-node in-memory processing engines struggle to scale efficiently when analyzing multi-year, multi-gigabyte power telemetry spanning hundreds of thousands of readings. Key operational challenges include:
- Handling instrumentation noise (such as negative sensor drift on solar meters during nighttime hours).
- Processing heterogeneous time granularities and formats without loss of temporal fidelity.
- Calculating distributed aggregations across millions of key-value pairs to detect critical peak stress events and renewable supply gaps.

### 2.3 Proposed Solution
By leveraging the Apache Hadoop ecosystem—specifically the Hadoop Distributed File System (HDFS) for fault-tolerant raw and processed storage, and the YARN-managed MapReduce compute paradigm for distributed data reduction—this project processes the full national electricity dataset in parallel batch jobs.

---

## 3. Project Objectives
1. **Infrastructure & Environment Validation:** Configure, harden, and verify a functioning single-node pseudo-distributed Hadoop 3.5.0 cluster with HDFS and YARN daemons on Ubuntu 22.04 LTS (WSL2).
2. **Data Pipeline & Quality Assurance:** Ingest real historical SCADA/PMU datasets from Grid-India, clean malformed headers, clamp quiescent instrumentation noise, and build a deterministic 24-record verification sample alongside the full dataset.
3. **Core Distributed Analytics:** Implement 5 custom Java Hadoop MapReduce jobs to calculate diurnal load curves, peak demand events, solar/wind production, net load requirements, and monthly growth trends.
4. **Automated Verification:** Validate data integrity using JUnit 5 unit tests and compare sample MapReduce outputs against hand-calculated mathematical benchmarks.
5. **Visualization & Dashboard:** Generate publication-quality visual plots and an interactive Streamlit web dashboard for academic demonstration.

---

## 4. Dataset & Data Quality Assessment

### 4.1 Dataset Origin
- **Source:** Mendeley Data (Dataset ID: `y58jknpgs8`, Version 2).
- **Contributing Institution:** North-Eastern Regional Load Despatch Centre (NERLDC), Grid-India, Ministry of Power, Government of India.
- **Coverage Period:** September 2021 – June 2025 (historical continuous telemetry).
- **Volume:** 29 raw monthly Microsoft Excel files totaling 730 MB.

### 4.2 Raw vs Processed Schema
The raw files contain internal SCADA analog tags alongside PMU inertia readings. The data pipeline standardizes these into a structured CSV schema:

| Column Name | Data Type | Physical Meaning | Unit |
|---|---|---|---|
| `timestamp` | String | ISO-8601 Date and Time | `YYYY-MM-DD HH:MM:SS` |
| `year`, `month`, `day` | Integer | Calendar date components | Calendar units |
| `hour`, `minute` | Integer | Diurnal time components | 0–23, 0–59 |
| `region` | String | Grid Network Identifier | E.g., `National_NLDC` |
| `demand_mw` | Double | Total Electrical Power Demand | Megawatts (MW) |
| `solar_mw` | Double | Grid-Connected Solar Generation | Megawatts (MW) |
| `wind_mw` | Double | Grid-Connected Wind Generation | Megawatts (MW) |
| `hydro_mw` | Double | Hydroelectric Generation | Megawatts (MW) |
| `thermal_mw` | Double | Coal/Lignite Thermal Generation | Megawatts (MW) |
| `nuclear_mw` | Double | Nuclear Power Generation | Megawatts (MW) |
| `total_gen_mw` | Double | Total Generation Dispatch | Megawatts (MW) |

### 4.3 Data Quality & Cleaning Anomalies
1. **Negative Sensor Noise:** Solar irradiance sensors at night exhibited minor negative baseline noise (e.g. `-38.75 MW` in `August 2022.xlsx`). The parser safely clamps these to `0.0 MW`.
2. **Repeated Header Rows:** Multi-year compilation sheets contained embedded text headers in mid-stream rows (e.g. `"Timestamp"` strings). The `RecordParser` detects and drops non-numeric rows.
3. **Missing Demand Values:** When demand was unrecorded (`#N/A`), it was reconstructed from the conservation of energy sum (`thermal + hydro + gas + nuclear + wind + solar`).
4. **Deduplication:** A composite uniqueness constraint on `(timestamp, region)` eliminated duplicate telemetry ticks.

---

## 5. System Architecture & Methodology

```mermaid
graph TD
    subgraph Storage_and_Ingestion["Data Ingestion & HDFS Storage"]
        Raw["Raw SCADA Workbooks (29 Files, 730 MB)"]
        Pre["scripts/preprocess_data.py"]
        CleanCSV["smartgrid_cleaned_data.csv (298,667 rows, 32.9 MB)"]
        SampleCSV["sample_smartgrid_test.csv (24 rows)"]
        HDFS_In["HDFS Storage: /smartgrid/input/"]

        Raw --> Pre
        Pre --> CleanCSV
        Pre --> SampleCSV
        CleanCSV -->|hdfs dfs -put| HDFS_In
        SampleCSV -->|hdfs dfs -put| HDFS_In
    end

    subgraph MapReduce_Processing["Distributed Compute (YARN / MapReduce)"]
        Driver["SmartGridDriver (Master CLI Controller)"]
        J1["Job 1: HourlyDemandAnalysis"]
        J2["Job 2: PeakDemandAnalysis"]
        J3["Job 3: RenewableGenerationAnalysis"]
        J4["Job 4: DemandVsRenewableAnalysis"]
        J5["Job 5: MonthlyTrendAnalysis"]

        HDFS_In --> Driver
        Driver --> J1 & J2 & J3 & J4 & J5
    end

    subgraph Output_and_UI["Analytics & Presentation"]
        HDFS_Out["HDFS Output: /smartgrid/output/"]
        Local_Out["output/ Directory (part-r-00000 files)"]
        Charts["charts/ Directory (*.png)"]
        Streamlit["Streamlit Dashboard (http://localhost:8501)"]

        J1 & J2 & J3 & J4 & J5 --> HDFS_Out
        HDFS_Out -->|hdfs dfs -get| Local_Out
        Local_Out --> Charts
        Local_Out --> Streamlit
        Charts --> Streamlit
    end
```

### MapReduce Computation Lifecycle:
1. **InputFormat & Splitting:** `FileInputFormat` partitions the 32.9 MB CSV across HDFS blocks.
2. **Mapper Execution:** Each Map task invokes `RecordParser`, extracts the relevant temporal or regional key, and emits intermediate key-value pairs.
3. **Shuffle & Sort:** The MapReduce framework groups intermediate keys across network/memory partitions.
4. **Reducer Aggregation:** Reducers aggregate metrics (min, max, average, sum, percentage share) and emit deterministic, tab-separated records.

---

## 6. Implementation Details of MapReduce Jobs

### Job 1: Regional & Hourly Demand Analysis (`HourlyDemandAnalysis.java`)
- **Key:** `Text(region + "\t" + String.format("%02d", hour))`
- **Value:** `DoubleWritable(demandMw)`
- **Reducer Output:** `Region \t Hour \t Count \t Avg_Demand \t Min_Demand \t Max_Demand \t Total_Demand`
- **Utility:** Constructs the 24-hour diurnal profile of India's power consumption.

### Job 2: Peak Demand Analysis (`PeakDemandAnalysis.java`)
- **Key:** `Text(YYYY-MM-DD)`
- **Value:** `Text(demandMw + "\t" + timestamp)`
- **Reducer Output:** `Date \t Peak_Demand_MW \t Peak_Timestamp \t Avg_Demand_MW \t Min_Demand_MW \t Count`
- **Utility:** Pinpoints the exact minute when peak load stress occurred.

### Job 3: Renewable Generation Analysis (`RenewableGenerationAnalysis.java`)
- **Key:** `Text(YYYY-MM)`
- **Value:** `Text(solarMw + "\t" + windMw + "\t" + totalGenMw)`
- **Reducer Output:** `Month \t Count \t Avg_Solar \t Avg_Wind \t Avg_RE \t Sum_Solar \t Sum_Wind \t RE_Share_%`
- **Utility:** Tracks the transition towards green energy in the national energy mix.

### Job 4: Demand vs Renewable Generation Balance (`DemandVsRenewableAnalysis.java`)
- **Key:** `Text(Hour)`
- **Value:** `Text(demandMw + "\t" + renewableMw)`
- **Reducer Output:** `Hour \t Avg_Demand \t Avg_RE \t Net_Demand \t Coverage_% \t Count`
- **Utility:** Evaluates the "Duck Curve" and net thermal capacity required to balance the grid when solar ramps down in the evening.

### Job 5: Monthly Demand Trends (`MonthlyTrendAnalysis.java`)
- **Key:** `Text(YYYY-MM)`
- **Value:** `Text(demandMw + "\t" + solarMw + "\t" + windMw + "\t" + totalGenMw)`
- **Reducer Output:** `Month \t Count \t Avg_Demand \t Peak_Demand \t Min_Demand \t Total_Solar \t Total_Wind \t Total_Demand`
- **Utility:** Analyzes multi-year load growth and seasonal variations (summer heatwave load vs winter baseline).

---

## 7. Results & Analysis

### 7.1 Key Empirical Findings (Measured vs Expected)

| Metric | Measured Value | Analysis & Physical Significance |
|---|---|---|
| **All-India Peak Demand** | **248,688.24 MW** | Recorded during peak summer air-conditioning demand. Represents extreme grid stress. |
| **Minimum Grid Demand** | **97,065.28 MW** | Recorded in winter late-night hours (03:00–04:00 AM). |
| **Average National Demand** | **182,158.52 MW** | Basal operational level required across India. |
| **Diurnal Trough Hour** | **03:00 IST (169,140 MW)** | Low industrial activity and residential sleeping period. |
| **Diurnal Peak Hour** | **20:00 IST (187,420 MW)** | Evening peak: commercial lighting, domestic appliances, and agricultural pumping. |
| **Maximum Solar Peak** | **64,701.19 MW** | Occurs strictly between 11:30 and 13:30 IST. |
| **Maximum Wind Peak** | **63,074.45 MW** | Occurs during monsoon gale seasons (June–August). |
| **Peak Renewable Share** | **15.80%** | Combined solar and wind contribution to total generation in high renewable months. |

### 7.2 Visual Plots Discussion

1. **Diurnal Electricity Demand Profile (`charts/01_hourly_demand_profile.png`):**
   Demonstrates a dual-peak profile with a daytime plateau and an evening crest at 20:00 IST, reflecting the lifestyle habits of Indian consumers.
2. **Peak vs Mean Demand Timeline (`charts/02_daily_peak_demand_timeline.png`):**
   Illustrates seasonal volatility, where daily peaks in May–June exceed winter peaks by over 50,000 MW.
3. **Renewable Generation & Grid Share (`charts/03_monthly_renewable_share.png`):**
   Highlights how wind production surges during the southwest monsoon, complementing summer solar output.
4. **Gross Demand vs Net Demand (`charts/04_demand_vs_renewable_balance.png`):**
   Clearly reveals the emergence of the Indian power grid "Duck Curve": solar energy dramatically depresses net thermal demand midday, but causes a steep ramp requirement between 17:00 and 20:00 as the sun sets.
5. **Monthly Demand Trends (`charts/05_monthly_demand_growth_trends.png`):**
   Shows sustained year-over-year load expansion from 2021 through 2025.

---

## 8. Testing & Verification

### 8.1 Automated Unit Tests (`SmartGridTest.java`)
Implemented in JUnit 5 and executed via Maven:
- `testValidRecordParsing`: Verifies correct parsing of all 14 fields.
- `testHeaderIgnored`: Asserts that CSV headers do not emit false records.
- `testNegativeNoiseClamped`: Validates that negative nighttime solar readings are clamped to zero.
- `testMalformedRowHandledGracefully`: Asserts non-crashing behavior on corrupt lines.
- `testNullOrEmptyLine`: Asserts boundary protection against null or whitespace-only inputs.
- **Result:** 5 of 5 tests passed in 0.426 seconds.

### 8.2 Sample vs Full Cluster Verification
- **Sample Dataset Verification:** A 24-hour hand-verifiable subset (`sample_smartgrid_test.csv`) was executed on YARN first. The resulting averages matched manual calculator checks with 0.00% error.
- **Full Dataset Verification:** The full 298,667 records were processed across all 5 jobs in under 2 minutes on the local YARN cluster, outputting clean, verified files.

---

## 9. Limitations & Constraints
1. **Single-Node Pseudo-Distributed Mode:** Due to execution on a single laptop environment, data replication was configured to 1 (`dfs.replication=1`). This validates algorithmic correctness and framework functionality but does not provide real physical hardware fault tolerance.
2. **Missing State-by-State Resolution:** The primary Mendeley dataset aggregates telemetry at the National Load Despatch Centre (`National_NLDC`) level, with regional inertia. Individual sub-station distributions were not available in this dataset.
3. **Historical Batch Processing:** MapReduce is designed for high-throughput batch analytics; it is not suited for sub-second real-time streaming operations.

---

## 10. Conclusion & Future Scope

### 10.1 Conclusion
The SmartGrid Analytics project successfully demonstrates that Apache Hadoop MapReduce is an effective, robust architecture for analyzing massive electrical telemetry. By applying Big Data techniques to 298,667 real-world data points, this project quantitatively proved the impact of renewable generation in offsetting peak demand and revealed the critical ramping challenges of grid balancing.

### 10.2 Future Scope
- **Apache Spark Migration:** Implementing in-memory transformations using Apache Spark / PySpark for iterative Machine Learning demand forecasting.
- **Apache Kafka Ingestion:** Adding an event-driven Kafka broker to ingest live SCADA streams before dumping micro-batches to HDFS.
- **Dynamic Battery Energy Storage (BESS) Sizing:** Utilizing net load results to model the optimal battery storage capacity needed to smooth the evening ramp.

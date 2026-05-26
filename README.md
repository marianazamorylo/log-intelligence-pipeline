Log Intelligence & Device Monitoring Pipeline
This project is a local data engineering prototype designed to collect, process, monitor, and analyze semi-structured log data from simulated IoT and Edge devices.

The main goal of this system is to provide infrastructure engineers with automated data cleaning tools, reliable storage, and an interactive dashboard for troubleshooting error spikes and monitoring device health.

Architecture Overview
The project structure cleanly separates individual engineering layers to ensure data isolation, modularity, and easy debugging:

Data Ingestion Layer: Synthetic log generators emit operational telemetry directly into data/raw/ as JSON files. The ETL pipeline identifies and processes the latest available batch.

Processing Layer (ETL): A Python script structures raw inputs, drops duplicates, removes incomplete rows, validates data formats (like timestamps), and applies Regex mapping to parse error sub-codes.

Storage Layer: PostgreSQL running as a Docker container. Data is mapped using a relational Star Schema (devices as a dimension table and device_events as a fact table).

Observability & Quality Layer: Tracks every pipeline execution. It captures success status, counts of processed/failed records, and errors, saving them to the pipeline_runs table and a local pipeline.log file.

Visualization Layer: A Streamlit web application running Plotly Express visuals to track device metrics, error rates, and failure timelines.

Tooling Decisions & Reasoning
Orchestration & OS: Docker & Docker-Compose
Ensures container isolation and identical runtime environments. It completely eliminates the "works on my machine" problem for the evaluation team, guaranteeing the platform boots up instantly with all dependencies pre-configured.

Database Engine: PostgreSQL (v16+)
An industry-standard relational engine chosen for its robust ACID compliance, superior analytical capabilities (window functions), and excellent native B-Tree indexing which ensures high-performance retrieval.

Data Processing: Python 3.13 & Pandas
Pandas enables vector-based, high-performance data manipulation, memory-efficient data cleaning routines, structural validation, and seamless integration with SQL database connectors.

Visualization: Streamlit & Plotly Express
Streamlit rapidly transforms data scripts into interactive, shareable web applications without frontend overhead. Plotly provides highly responsive, SVG-based interactive charts tailored for real-time zooming and filtering during live triage.

Observability: Native Logging Module
Replaces generic Python print statements with persistent, timestamp-enriched file logs (pipeline.log) graded strictly by severity levels (INFO, WARNING, CRITICAL), ensuring enterprise-grade auditability.

Data Schema & Sample Records
The system expects JSON log batches with the following properties:

timestamp: ISO-8601 string representing event occurrence in UTC.

device_id: Alpha-numeric unique hardware key (e.g., DEV-010).

device_type: Equipment category (Gateway, Sensor, Compute).

event_type: Log severity classifications (INFO, WARNING, ERROR).

message: Text description. When event_type is ERROR, a technical sub-code (e.g., ERR_002) is automatically extracted via regular expressions.

duration_ms: Numeric indicator of performance execution latency.

Step-by-Step Execution Guide
Follow these exact steps in your terminal to initialize the database, generate sample records, process them, and open the visual dashboard.

1. Launch the Containerized Database
Open your terminal in the root folder of the project (C:\Users\Asus\Desktop\test task) and run the following command to spin up PostgreSQL in the background:

docker-compose up -d

Note: Docker automatically applies the database configuration and tables specified inside sql/init_db.sql on startup.

2. Install Python Dependencies
Install all required libraries specified in the project requirements file:

python -m pip install -r requirements.txt

3. Generate Simulated Log Data
Run the generator script to create a fresh batch of synthetic device telemetry logs containing intentionally corrupted values, empty fields, duplicates, and anomaly spikes:

python generator.py

Verification: Check that a new timestamp-named JSON file has appeared inside the data/raw/ folder.

4. Execute the ETL Pipeline
Run the main ingestion and transformation algorithm to parse the newly generated raw file, clean it, and load the structured output into PostgreSQL:

python src/pipeline.py

Observability: Open and inspect the newly created pipeline.log file in your root directory to view data quality statistics and alert statuses.

5. Open the Web Analytics Dashboard
Launch the visualization app to explore the processed operational statistics and logs:

python -m streamlit run src/app.py

Important: If Streamlit prompts you for an email address in the terminal, leave the input completely blank and press Enter. Your web browser will automatically open the interface at http://localhost:8501.
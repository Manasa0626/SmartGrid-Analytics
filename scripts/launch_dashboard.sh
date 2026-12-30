#!/bin/bash
# launch_dashboard.sh
# Launches the Streamlit interactive dashboard.

export PATH=$PATH:/usr/local/bin:/home/praveen/.local/bin

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "Starting SmartGrid Analytics Interactive Dashboard..."
echo "Access the dashboard in your Windows browser at: http://localhost:8501"

streamlit run "$BASE_DIR/dashboard/app.py" --server.port 8501 --server.headless true

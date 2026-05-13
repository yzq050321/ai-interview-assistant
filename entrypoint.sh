#!/bin/sh
set -e

if [ -f "bin/activate" ]; then
    . bin/activate
fi

pip install --no-cache-dir -r requirements.txt

PORT="${PORT:-8501}"
exec streamlit run app.py --server.address=0.0.0.0 --server.port="${PORT}" --server.headless true --browser.gatherUsageStats=false
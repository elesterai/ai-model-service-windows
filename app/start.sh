#!/bin/bash

echo "Starting FastAPI service..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 &

echo "Starting Streamlit UI..."
streamlit run app/ui.py --server.port 8501 --server.address 0.0.0.0 &

# Wait for any process to exit
wait -n

# Exit with status of process that exited first
exit $?
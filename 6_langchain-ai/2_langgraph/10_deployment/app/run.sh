#!/bin/bash
# Streamlit Frontend Startup Script for Linux/macOS

echo ""
echo "Starting Streamlit Frontend..."
echo ""

# Set default API_BASE_URL if not set
if [ -z "$API_BASE_URL" ]; then
    export API_BASE_URL="http://localhost:8005"
    echo "API_BASE_URL not set. Using default: $API_BASE_URL"
fi

echo ""
echo "Starting Streamlit on port 8501..."
echo "Open your browser to: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop"
echo ""

streamlit run streamlit_app.py --server.port=8501 --server.address=0.0.0.0

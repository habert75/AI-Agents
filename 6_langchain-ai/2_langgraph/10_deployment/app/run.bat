@echo off
REM Streamlit Frontend Startup Script for Windows

echo.
echo Starting Streamlit Frontend...
echo.

REM Check if API_BASE_URL is set
if "%API_BASE_URL%"=="" (
    set API_BASE_URL=http://localhost:8005
    echo API_BASE_URL not set. Using default: %API_BASE_URL%
)

echo.
echo Starting Streamlit on port 8501...
echo Open your browser to: http://localhost:8501
echo.
echo Press Ctrl+C to stop
echo.

streamlit run streamlit_app.py --server.port=8501 --server.address=0.0.0.0

pause

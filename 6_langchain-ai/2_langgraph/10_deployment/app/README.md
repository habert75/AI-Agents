# Streamlit Frontend for AI Agent

A standalone web-based chat interface for interacting with the LangGraph AI Agent.

## 📋 Prerequisites

- Python 3.12+ (for local development)
- Docker & Docker Compose (for containerized deployment)
- FastAPI backend running (default: http://localhost:8005)

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# From the app folder
docker-compose up --build
```

Then open: http://localhost:8501

### Option 2: Windows Batch Script

```bash
cd app
run.bat
```

Then open: http://localhost:8501

### Option 3: Linux/macOS Shell Script

```bash
cd app
chmod +x run.sh
./run.sh
```

Then open: http://localhost:8501

### Option 4: Manual Setup

```bash
cd app
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Then open: http://localhost:8501

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the app folder (or copy from `.env.example`):

```bash
# API Base URL (where the FastAPI backend is running)
API_BASE_URL=http://localhost:8005
```

### For Docker

When using docker-compose, set environment variables:

```bash
# Run with custom API URL
API_BASE_URL=http://remote-server:8005 docker-compose up
```

Or add to a `.env` file in the app folder:

```env
API_BASE_URL=http://remote-server:8005
```

## 🐳 Docker Deployment

### Build and Run

```bash
# Build image
docker build -t streamlit-frontend .

# Run container
docker run -p 8501:8501 \
  -e API_BASE_URL=http://localhost:8005 \
  streamlit-frontend
```

### Or with Docker Compose

```bash
# Build and run
docker-compose up --build

# Run in background
docker-compose up -d

# Stop
docker-compose down

# View logs
docker-compose logs -f
```

### View Running Container

```bash
docker ps
```

### Access Container Shell

```bash
docker-compose exec streamlit-frontend bash
```

## ✨ Features

- 💬 Real-time chat interface
- 📋 Session management with conversation history
- 🏥 API health monitoring
- 📊 Conversation statistics
- 🗑️ Clear conversation button
- 🔄 Create new sessions
- ⏰ Message timestamps

## 📁 File Structure

```
app/
├── streamlit_app.py           Main Streamlit application
├── Dockerfile                 Docker image definition
├── docker-compose.yml         Docker Compose configuration
├── requirements.txt           Python dependencies
├── .dockerignore              Files to exclude from Docker image
├── .env.example               Example environment variables
├── run.bat                    Windows startup script
├── run.sh                     Linux/macOS startup script
├── .streamlit/
│   └── config.toml            Streamlit configuration
└── README.md                  This file
```

## 🔗 Connecting to Backend

### Local Development (Default)
Backend should be running on: `http://localhost:8005`

```bash
uvicorn main:app --host 0.0.0.0 --port 8005
```

### Docker Backend on Same Host
If backend is in a separate Docker container on the same host:

```bash
# Backend container must be running first
docker run -p 8005:8005 langgraph-agent

# In app/.env:
API_BASE_URL=http://localhost:8005
```

### Docker Backend on Different Host
If backend is on a different machine:

```bash
# In app/.env or environment:
API_BASE_URL=http://backend-host:8005
```

### Docker Compose Networks (Advanced)
If both are in the same docker-compose.yml with network:

```yaml
API_BASE_URL=http://langgraph-agent:8005
```

## 🆘 Troubleshooting

### "API Unavailable" Error
Make sure the FastAPI backend is running:
```bash
# Check if backend is accessible
curl http://localhost:8005/health
```

If not running, start it:
```bash
# From the parent 10_deployment folder
uvicorn main:app --host 0.0.0.0 --port 8005
```

### Port 8501 Already in Use

**Local:**
```bash
streamlit run streamlit_app.py --server.port 8502
```

**Docker:**
```bash
docker-compose up -p 8502:8501
```

Or modify docker-compose.yml:
```yaml
ports:
  - "8502:8501"
```

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### Docker Build Fails
```bash
# Rebuild without cache
docker-compose up --build --no-cache
```

## 🏗️ Architecture

```
┌────────────────────┐
│  Your Browser      │
│  localhost:8501    │
└────────┬───────────┘
         │
         │ HTTP
         ▼
┌────────────────────┐
│  Streamlit App     │
│  (This folder)     │
└────────┬───────────┘
         │
         │ API Calls
         │ (HTTP POST)
         ▼
┌────────────────────┐
│  FastAPI Backend   │
│  localhost:8005    │
│                    │
│ ├─ LangGraph Agent │
│ ├─ LLM (GPT-4)    │
│ └─ MCP Tools       │
└────────────────────┘
```

## 🔐 Security Notes

- Never expose API keys in frontend code
- Use environment variables for configuration
- Keep `.env` files out of version control
- In production, add authentication to FastAPI backend
- Use HTTPS instead of HTTP
- Implement rate limiting on backend

## 📞 Support

- Check that the FastAPI server is running
- Verify `API_BASE_URL` is set correctly
- Check browser console for error messages
- Ensure Python 3.12+ is installed (for local dev)
- Review logs: `docker-compose logs -f`

## 📚 How It Works

1. User types a message in the Streamlit interface
2. Message is sent to FastAPI backend via HTTP POST to `/agent` endpoint
3. Backend processes with LangGraph agent
4. Response is returned and displayed in chat
5. Conversation history is maintained in the session
6. Session data is stored on the backend

## 🎯 Next Steps

1. **Local Testing:** Run `streamlit run streamlit_app.py`
2. **Docker Testing:** Run `docker-compose up --build`
3. **Production Deployment:** Use Docker image with proper environment config

---

**Version:** 1.0.0  
**Created:** 2026-01-05  
**Type:** Standalone Deployment


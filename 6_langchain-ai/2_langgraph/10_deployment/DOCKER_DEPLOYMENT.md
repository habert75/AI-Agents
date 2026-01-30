# Docker Deployment Guide

## Overview

The FastAPI backend and Streamlit frontend are **separate deployments**:
- Backend: Single docker-compose.yml in `10_deployment/`
- Frontend: Separate docker-compose.yml in `10_deployment/app/`

This allows independent scaling, updates, and deployment of each service.

## 🚀 Quick Start

### Deploy Backend (FastAPI + LangGraph Agent)
```bash
# From 10_deployment folder
docker-compose up --build
```

Backend runs on: http://localhost:8005

### Deploy Frontend (Streamlit) - Separate
```bash
# From 10_deployment/app folder
docker-compose up --build
```

Frontend runs on: http://localhost:8501

## 📋 Prerequisites

- Docker installed
- Docker Compose installed
- `.env` file in the `10_deployment` folder with API keys:
  ```
  OPENAI_API_KEY=sk-...
  TAVILY_API_KEY=tvly-...
  ```

## 🏗️ Deployment Architecture

```
┌─────────────────────────────────────────┐
│         Backend Deployment              │
│  (From 10_deployment/)                  │
│                                         │
│  docker-compose.yml                     │
│  ├── FastAPI Backend (Port 8005)        │
│  └── LangGraph Agent                    │
│                                         │
│  .env (API Keys)                        │
└────────────────┬────────────────────────┘
                 │
                 │ HTTP API Calls
                 │ (Port 8005)
                 │
┌────────────────▼────────────────────────┐
│      Frontend Deployment                │
│  (From 10_deployment/app/)              │
│                                         │
│  docker-compose.yml                     │
│  └── Streamlit Frontend (Port 8501)     │
│                                         │
│  .env (API_BASE_URL=http://...:8005)    │
└─────────────────────────────────────────┘
```

## 📂 Deployment Locations

### Backend (`10_deployment/`)
```
docker-compose.yml              ← Main backend compose file
├── service: langgraph-agent
├── port: 8005
├── requires: Dockerfile, main.py, agent.py
└── requires: .env with API keys
```

### Frontend (`10_deployment/app/`)
```
docker-compose.yml              ← Frontend compose file (NEW)
├── service: streamlit-frontend
├── port: 8501
├── requires: Dockerfile, streamlit_app.py
└── requires: API_BASE_URL env variable
```

## 🎯 Deployment Scenarios

### Scenario 1: Both Services on Same Host

**Terminal 1 - Start Backend:**
```bash
cd 10_deployment
docker-compose up --build
# Backend: http://localhost:8005
```

**Terminal 2 - Start Frontend:**
```bash
cd 10_deployment/app
docker-compose up --build
# Frontend: http://localhost:8501
```

### Scenario 2: Backend and Frontend on Different Hosts

**Host A - Start Backend:**
```bash
cd 10_deployment
docker-compose up --build
# Backend accessible at: http://<host-a-ip>:8005
```

**Host B - Start Frontend:**
```bash
cd 10_deployment/app
API_BASE_URL=http://<host-a-ip>:8005 docker-compose up --build
# Frontend: http://localhost:8501
```

### Scenario 3: Production with Custom Ports

**Backend:**
```bash
# Run on custom port
docker-compose up -p 8005:8005 --build
```

**Frontend:**
```bash
# Run on custom port with remote backend
API_BASE_URL=https://backend.example.com docker-compose -p 8502:8501 up --build
```

## 🔧 Common Commands

### Backend Commands
```bash
# From 10_deployment/
docker-compose up --build          # Start with rebuild
docker-compose up -d               # Start in background
docker-compose down                # Stop containers
docker-compose logs -f             # View logs
docker-compose ps                  # List containers
```

### Frontend Commands
```bash
# From 10_deployment/app/
docker-compose up --build          # Start with rebuild
docker-compose up -d               # Start in background
docker-compose down                # Stop containers
docker-compose logs -f             # View logs
docker-compose ps                  # List containers
```

## 🔗 Connectivity

### When Services are on Same Host
Frontend can reach backend at:
- `http://localhost:8005` (from host)
- `http://host.docker.internal:8005` (from Docker container on Mac/Windows)

### When Services are on Different Hosts
Frontend needs:
```bash
API_BASE_URL=http://<backend-host-ip>:8005
```

## 🐳 Docker Image Details

### Backend Image
- Base: `python:3.12-slim`
- Port: 8005
- Entry: `uvicorn main:app --host 0.0.0.0 --port 8005`
- Built from: `Dockerfile`

### Frontend Image
- Base: `python:3.12-slim`
- Port: 8501
- Entry: `streamlit run streamlit_app.py`
- Built from: `app/Dockerfile`

## 📊 Logs and Monitoring

### View Backend Logs
```bash
cd 10_deployment
docker-compose logs -f langgraph-agent
```

### View Frontend Logs
```bash
cd 10_deployment/app
docker-compose logs -f streamlit-frontend
```

### View All Logs
```bash
# From 10_deployment/
docker-compose logs -f
```

## 🆘 Troubleshooting

### Frontend Can't Connect to Backend
**Issue:** "API Unavailable" in Streamlit

**Solution:** Check backend is running
```bash
# From 10_deployment/
docker-compose up

# In another terminal, verify:
curl http://localhost:8005/health
```

Then ensure frontend has correct API_BASE_URL:
```bash
cd app
API_BASE_URL=http://localhost:8005 docker-compose up
```

### Port Already in Use
```bash
# Stop all containers
docker-compose down

# Or use different port
docker-compose up -p 8502:8501
```

### Build Fails
```bash
# Clean and rebuild
docker-compose down -v
docker-compose up --build --no-cache
```

### Container Exits Immediately
```bash
# Check logs
docker-compose logs
```

## 🔐 Security Best Practices

### 1. API Keys
- Store in `.env` file (backend folder only)
- Never commit to git
- Use `.gitignore` to exclude

### 2. Frontend Environment
- Use `.env` file with `API_BASE_URL`
- Don't include API keys in frontend
- For production, use secrets manager

### 3. Network Security
- Use HTTPS in production (add reverse proxy)
- Restrict network access to backend
- Use internal networks for inter-service communication

### 4. Image Security
- Scan images: `docker scan image-name`
- Keep base images updated
- Use minimal base images
- Don't run as root user

## 📈 Production Checklist

- [ ] Both `.env` files are created and in `.gitignore`
- [ ] Use HTTPS with reverse proxy (nginx)
- [ ] Set resource limits in docker-compose.yml
- [ ] Enable health checks
- [ ] Set up logging and monitoring
- [ ] Use secrets manager instead of .env
- [ ] Test failover and recovery
- [ ] Document the deployment process
- [ ] Set up CI/CD pipeline
- [ ] Plan backup strategy

## 📚 File Structure

```
10_deployment/
├── docker-compose.yml        ← Backend compose (DO NOT include frontend)
├── Dockerfile                ← Backend image
├── main.py                   ← FastAPI server
├── agent.py                  ← LangGraph agent
├── pyproject.toml            ← Backend dependencies
├── .env                      ← Backend API keys
│
└── app/
    ├── docker-compose.yml    ← Frontend compose (SEPARATE)
    ├── Dockerfile            ← Frontend image
    ├── streamlit_app.py      ← Streamlit app
    ├── requirements.txt      ← Frontend dependencies
    ├── .env.example          ← Example frontend config
    └── README.md             ← Frontend docs
```

## ✅ Verification Checklist

**Backend:**
- [ ] `docker-compose up` from 10_deployment/
- [ ] http://localhost:8005/health returns 200
- [ ] Logs show successful startup

**Frontend:**
- [ ] `docker-compose up` from 10_deployment/app/
- [ ] http://localhost:8501 loads in browser
- [ ] Sidebar shows green API status ✅
- [ ] Can send message and receive response ✓

## 🚀 Deployment Steps

### First Time Setup

1. **Backend:**
   ```bash
   cd 10_deployment
   # Create .env with API keys
   docker-compose up --build
   ```

2. **Frontend:**
   ```bash
   cd 10_deployment/app
   # Create .env with API_BASE_URL
   docker-compose up --build
   ```

3. **Verify:**
   - Open http://localhost:8501
   - Check API status (should be green)
   - Send test message
   - Verify response ✓

### Updates

**Backend Update:**
```bash
cd 10_deployment
docker-compose down
git pull  # or update files
docker-compose up --build
```

**Frontend Update:**
```bash
cd 10_deployment/app
docker-compose down
git pull  # or update files
docker-compose up --build
```

## 🎯 Next Steps

1. **Backend:** `cd 10_deployment && docker-compose up --build`
2. **Frontend:** `cd 10_deployment/app && docker-compose up --build`
3. **Access:** http://localhost:8501
4. **Test:** Send a message and verify response

---

**Version:** 1.0.0  
**Created:** 2026-01-05  
**Deployment Type:** Separate Services (Backend + Frontend)


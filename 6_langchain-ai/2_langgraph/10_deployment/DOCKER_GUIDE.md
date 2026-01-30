# LangGraph Agent Docker Deployment Guide

This guide explains how to deploy your LangGraph agent as a Docker container locally.

## Prerequisites

- Docker installed on your system ([Download Docker Desktop](https://www.docker.com/products/docker-desktop))
- Docker running (start Docker Desktop or Docker daemon)
- Valid API keys set in `.env` file

## Files Created

- **Dockerfile**: Defines the Docker image for the agent
- **docker-compose.yml**: Docker Compose configuration for easy container management
- **.dockerignore**: Excludes unnecessary files from Docker build

## Quick Start

### 1. Verify Environment Variables

Make sure your `.env` file contains all required API keys:

```
OPENAI_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=your_project
LANGSMITH_API_KEY=your_key_here
```

### 2. Build the Docker Image

```bash
# Navigate to the deployment folder
cd "C:\Users\Admin\Documents\Training\AI Agents\Lesson1\AI-Agents-2\6_langchain-ai\2_langgraph\10_deployment"

# Build using docker-compose (recommended)
docker-compose build

# OR build directly with Docker
docker build -t langgraph-agent:latest .
```

### 3. Run the Container

Using Docker Compose (recommended):
```bash
docker-compose up
```

Using Docker directly:
```bash
docker run --env-file .env -p 8005:8005 --name langgraph-agent langgraph-agent:latest
```

### 4. Test the Agent

Once the container is running, test it in a new PowerShell window:

```powershell
# Health check
curl -X GET http://localhost:8005/health

# Call the agent
curl -X POST http://localhost:8005/agent `
  -H "Content-Type: application/json" `
  -d '{"message": "Hello! Can you get me a plate of spaghetti?"}'

# Get session history
curl -X GET http://localhost:8005/agent/sessions/{session_id}

# Clear a session
curl -X DELETE http://localhost:8005/sessions/{session_id}
```

## Common Commands

### View Running Containers
```bash
docker ps
```

### View Container Logs
```bash
docker-compose logs -f langgraph-agent
```

### Stop the Container
```bash
docker-compose down
```

### Remove the Image
```bash
docker rmi langgraph-agent:latest
```

### Rebuild and Run (Fresh Start)
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

## Environment Variables

The following environment variables are passed to the container:

- **OPENAI_API_KEY**: OpenAI API key for the LLM
- **TAVILY_API_KEY**: Tavily MCP server API key
- **LANGSMITH_TRACING**: Enable LangSmith tracing (true/false)
- **LANGSMITH_ENDPOINT**: LangSmith endpoint URL
- **LANGSMITH_PROJECT**: LangSmith project name
- **LANGSMITH_API_KEY**: LangSmith API key

## Troubleshooting

### Container exits immediately
Check logs: `docker-compose logs langgraph-agent`

### Port already in use (8005)
Either:
- Kill the process using port 8005
- Change the port mapping in docker-compose.yml (e.g., `"8006:8005"`)
- Stop other containers using the port

### API key errors
Verify your `.env` file has valid API keys without extra quotes

### Build fails
Ensure Python 3.12 is compatible with your dependencies
Try building without cache: `docker-compose build --no-cache`

## Production Considerations

For production deployment:

1. **Use environment variable files** instead of .env in docker-compose.yml
2. **Remove sensitive API keys** from the Dockerfile
3. **Add health check** to docker-compose.yml
4. **Use Docker secrets** for sensitive data
5. **Consider using** production-grade servers (Gunicorn)
6. **Add volume** for logs and persistent data
7. **Set resource limits** (memory, CPU)
8. **Use multi-stage builds** to reduce image size

## Kubernetes (Docker Desktop)

1) Build the image locally (Docker Desktop shares images with its cluster):
```
docker build -t langgraph-agent:latest .
```

2) Create secrets (edit first) and apply:
```
cd k8s
notepad secret.example.yaml
kubectl apply -f secret.example.yaml
```

3) Deploy:
```
kubectl apply -f deployment.yaml
```

4) Access the service:
- Docker Desktop usually maps LoadBalancer to localhost. Check:
```
kubectl get svc langgraph-agent
```
- If no external IP is assigned, port-forward:
```
kubectl port-forward svc/langgraph-agent 8005:8005
```

5) Test:
```
curl -X GET http://localhost:8005/health
```

6) Cleanup:
```
kubectl delete -f deployment.yaml
kubectl delete secret langgraph-agent-secrets
```

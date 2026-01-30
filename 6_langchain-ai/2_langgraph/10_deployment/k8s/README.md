# Kubernetes deployment (Docker Desktop)

## Files
- deployment.yaml: Deployment + Service
- secret.example.yaml: Secret template for API keys

## Prerequisites
- Docker Desktop with Kubernetes enabled
- kubectl configured to point to the Docker Desktop cluster

## Steps
1) Build the image locally (Docker Desktop shares images with its Kubernetes):
```
docker build -t langgraph-agent:latest ..
```

2) Create the secrets (edit values first):
```
# Edit the file to add your real keys
notepad secret.example.yaml

# Apply to cluster
kubectl apply -f secret.example.yaml
```

3) Deploy the agent:
```
kubectl apply -f deployment.yaml
```

4) Check status:
```
kubectl get pods
kubectl get svc langgraph-agent
```

5) Port-forward (reliable on Docker Desktop):
```
kubectl port-forward svc/langgraph-agent 8005:8005
```
Then call the API at http://localhost:8005/agent.

6) Test:
```
curl -X GET http://localhost:8005/health
curl -X POST http://localhost:8005/agent \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello! Can you get me a plate of spaghetti?"}'
```

7) Tear down:
```
kubectl delete -f deployment.yaml
kubectl delete secret langgraph-agent-secrets
```

## Notes
- The Deployment uses `imagePullPolicy: IfNotPresent` so it will use your locally built image on Docker Desktop.
- The Service is `LoadBalancer`; Docker Desktop maps it to localhost. If it does not, use the port-forward in step 5.
- Keep real keys out of source control; use kubectl create secret or a sealed secret in production.

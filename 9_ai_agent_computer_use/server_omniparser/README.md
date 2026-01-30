# Run

```bash
uv run server.py
```

# Docker

Build

```bash
docker build --no-cache --progress=plain -t my-omniparser-server:0.0.1 .
```

Run

```bash
docker run --name my-omniparser-server -p 8500:8500 --gpus all my-omniparser-server:0.0.1
```

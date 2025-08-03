# Docker Research Documentation

## Overview
This document contains research findings on Docker best practices for creating a container that runs both tmux and FastAPI together.

## 1. Multi-Process Container Approaches

### Docker's Philosophy
Docker recommends "one service per container" but acknowledges multi-process containers are sometimes necessary.

### Recommended Approaches

#### Wrapper Script Method
```bash
#!/bin/bash
# Start tmux server in background
tmux start-server &
# Start FastAPI application
uvicorn main:app --host 0.0.0.0 --port 8000 &
# Wait for any process to exit
wait -n
exit $?
```

#### Supervisord Configuration
```ini
[supervisord]
nodaemon=true

[program:tmux]
command=tmux start-server
autorestart=true

[program:fastapi]
command=uvicorn main:app --host 0.0.0.0 --port 8000
autorestart=true
```

## 2. Multi-Stage Builds for Optimization

```dockerfile
# Build stage
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

# Production stage
FROM python:3.11-slim
RUN apt-get update && apt-get install -y tmux && rm -rf /var/lib/apt/lists/*
COPY --from=builder /root/.local /root/.local
COPY . /app
WORKDIR /app
```

**Benefits:**
- Reduced final image size
- Separate build and runtime environments
- Enhanced security through minimal production images

## 3. Security Best Practices

### Core Principles
- Run processes as non-root users
- Minimize exposed ports and services
- Use resource limits
- Avoid running system-wide services

### Implementation
```dockerfile
# Create non-root user
RUN useradd -m -u 1000 appuser
USER appuser
# Use specific port binding
EXPOSE 8000
```

## 4. Process Management Strategies

### Using Init System
- Use `--init` flag when running containers
- Ensures proper signal propagation
- Prevents zombie processes

### Signal Handling
```dockerfile
ENTRYPOINT ["./entrypoint.sh"]
CMD ["--production"]
```

Use `exec` form in CMD/ENTRYPOINT for proper signal propagation.

## 5. Graceful Shutdown

### Key Considerations
- Main process (PID 1) handles signals
- Implement graceful shutdown in wrapper scripts
- Proper cleanup of tmux sessions

### Example Entrypoint Script
```bash
#!/bin/bash
trap 'kill -TERM $PID' TERM INT
tmux start-server &
uvicorn main:app --host 0.0.0.0 --port 8000 &
PID=$!
wait $PID
```

## 6. Volume Mounts and Data Persistence

```dockerfile
# Application data
VOLUME ["/app/data", "/app/logs"]
# tmux session persistence
VOLUME ["/tmp/tmux-sessions"]
```

**Best Practices:**
- Use named volumes for persistent data
- Mount volumes as read-only when write access isn't needed
- Separate application data from temporary files

## 7. Network Configuration

### Port Exposure
```dockerfile
EXPOSE 8000
```

### Runtime Configuration
```bash
# Bind to specific host interface
docker run -p 127.0.0.1:8000:8000 myapp

# Allow external access
docker run -p 8000:8000 myapp
```

### Security Considerations
- Use user-defined networks for container communication
- Minimize exposed ports
- Consider reverse proxy for production

## Complete Dockerfile Example

```dockerfile
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
# Install tmux and create non-root user
RUN apt-get update && \
    apt-get install -y tmux && \
    rm -rf /var/lib/apt/lists/* && \
    useradd -m -u 1000 appuser

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application files
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
COPY . /app

WORKDIR /app
USER appuser
EXPOSE 8000

# Data persistence
VOLUME ["/app/data"]

ENTRYPOINT ["/entrypoint.sh"]
```

## Entrypoint Script Example

```bash
#!/bin/bash
set -e

# Handle shutdown gracefully
shutdown() {
    echo "Shutting down..."
    # Kill tmux sessions
    tmux kill-server 2>/dev/null || true
    # Wait for processes to exit
    wait
    exit 0
}

trap shutdown SIGTERM SIGINT

# Start tmux server
tmux start-server
echo "tmux server started"

# Start FastAPI
exec uvicorn main:app --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$!

# Wait for FastAPI to exit
wait $FASTAPI_PID
```

## Key Recommendations

1. **Process Management**: Use supervisord for complex scenarios or a simple bash script for basic needs
2. **Security**: Always run as non-root user and minimize attack surface
3. **Init System**: Use `--init` flag or lightweight init system for proper signal handling
4. **Multi-Stage Builds**: Optimize image size and security
5. **Graceful Shutdown**: Implement proper signal handling and cleanup
6. **Data Persistence**: Use volumes for session data and logs
7. **Network Security**: Minimize exposed ports and use specific bindings
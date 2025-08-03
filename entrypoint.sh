#!/bin/bash
set -e

# Start tmux server
tmux start-server
echo "tmux server started"

# Start FastAPI application
# Add proxy headers support for environments like GitHub Codespaces
if [ "$CODESPACES" = "true" ]; then
    echo "Running in GitHub Codespaces - enabling proxy headers"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'
else
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000
fi
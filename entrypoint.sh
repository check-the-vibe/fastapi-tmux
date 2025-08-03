#!/bin/bash
set -e

# Start tmux server
tmux start-server
echo "tmux server started"

# Start FastAPI application
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
FROM python:3.11-slim

# Install system dependencies including tmux
RUN apt-get update && apt-get install -y \
    tmux \
    curl \
    git \
    sudo \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 20 (required for Claude Code)
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# Install Claude Code CLI
RUN npm install -g @anthropic-ai/claude-code

# Create non-root user
ARG USERNAME=appuser
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME \
    && echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create entrypoint script
RUN echo '#!/bin/bash\n\
set -e\n\
\n\
# Start tmux server\n\
tmux start-server\n\
echo "tmux server started"\n\
\n\
# Start FastAPI application\n\
exec uvicorn app.main:app --host 0.0.0.0 --port 8000' > /entrypoint.sh && \
    chmod +x /entrypoint.sh

# Switch to non-root user
USER $USERNAME

# Expose port
EXPOSE 8000

# Set environment variable for API key (can be overridden at runtime)
ENV API_KEY=default-api-key

# Run entrypoint
ENTRYPOINT ["/entrypoint.sh"]
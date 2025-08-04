FROM python:3.11-slim

# Install system dependencies including tmux and git-lfs
RUN apt-get update && apt-get install -y \
    tmux \
    curl \
    git \
    git-lfs \
    sudo \
    build-essential \
    nano \
    vim \
    jq \
    wget \
    openssh-client \
    ca-certificates \
    locales \
    && rm -rf /var/lib/apt/lists/* \
    && git lfs install

# Generate locale
RUN locale-gen en_US.UTF-8
ENV LANG=en_US.UTF-8
ENV LANGUAGE=en_US:en
ENV LC_ALL=en_US.UTF-8

# Install Node.js 20 (required for Claude Code)
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && \
    apt-get install -y nodejs && \
    rm -rf /var/lib/apt/lists/*

# Install Claude Code CLI
RUN npm install -g @anthropic-ai/claude-code

# Create non-root user with same UID as GitHub Codespaces default
ARG USERNAME=appuser
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME \
    && echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

# Create directories for persistent data
RUN mkdir -p /home/$USERNAME/.tmux \
    && mkdir -p /home/$USERNAME/.cache \
    && mkdir -p /home/$USERNAME/.config \
    && chown -R $USERNAME:$USERNAME /home/$USERNAME

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Copy entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Set proper permissions
RUN chown -R $USERNAME:$USERNAME /app

# Switch to non-root user
USER $USERNAME

# Configure tmux
RUN echo "set -g mouse on" > ~/.tmux.conf \
    && echo "set -g history-limit 10000" >> ~/.tmux.conf \
    && echo "set -g status-interval 1" >> ~/.tmux.conf

# Expose port
EXPOSE 8000

# Environment variables with defaults
ENV API_KEY=default-api-key
ENV DEFAULT_API_KEY=default-mcp-key
ENV ALLOWED_ORIGINS=*
ENV PYTHONUNBUFFERED=1
ENV TMUX_TMPDIR=/tmp

# GitHub Codespaces environment detection
ENV CODESPACES=${CODESPACES:-false}
ENV GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN=${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-}
ENV CODESPACE_NAME=${CODESPACE_NAME:-}

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

# Run entrypoint
ENTRYPOINT ["/entrypoint.sh"]
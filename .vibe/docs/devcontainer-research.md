# DevContainer Research Documentation

## Overview
This document contains research findings on Claude Code devcontainer setup for the fastapi-tmux project.

## How DevContainers Work with Claude Code

### Core Integration
- Claude Code provides a secure, isolated development environment built on Node.js 20
- Integrates seamlessly with VS Code's Remote - Containers extension
- Includes essential development tools like git, ZSH, fzf, and the Claude Code CLI
- Implements custom firewall restrictions for security

### Security Model
- Default-deny network policy that blocks external access
- Custom firewall using iptables and ipsets
- Precise access control for outbound connections
- Isolated from the host system while preserving necessary Docker functionality

## Configuration Options and Best Practices

### Key Configuration Files
1. **devcontainer.json** - Controls container settings, extensions, and volume mounts
2. **Dockerfile** - Defines container image and installed tools  
3. **init-firewall.sh** - Establishes network security rules

### Essential Configuration Elements
```json
{
  "name": "FastAPI Tmux Development",
  "build": {
    "dockerfile": "Dockerfile",
    "args": {
      "TZ": "America/Los_Angeles",
      "PYTHON_VERSION": "3.11"
    }
  },
  "runArgs": [
    "--cap-add=NET_ADMIN",
    "--cap-add=NET_RAW"
  ],
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.black-formatter",
        "charliermarsh.ruff",
        "ms-python.mypy-type-checker"
      ],
      "settings": {
        "editor.formatOnSave": true,
        "python.defaultInterpreterPath": "/usr/local/bin/python"
      }
    }
  },
  "remoteUser": "vscode",
  "postCreateCommand": "pip install -r requirements.txt"
}
```

## Setting Up DevContainer for FastAPI-Tmux

### Recommended Dockerfile
```dockerfile
FROM python:3.11-slim

# Install system dependencies including tmux
RUN apt-get update && apt-get install -y \
    git \
    tmux \
    curl \
    sudo \
    iptables \
    ipset \
    iproute2 \
    dnsutils \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME \
    && echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

# Set up Python environment
COPY requirements.txt /tmp/
RUN pip install --upgrade pip \
    && pip install -r /tmp/requirements.txt

USER $USERNAME
```

### Project-Specific Considerations
- Include tmux in the base image for tmux integration features
- Add FastAPI development dependencies (uvicorn, pytest, black, ruff)
- Configure Python path and virtual environment handling
- Set up proper volume mounts for persistent tmux sessions

## VS Code and IDE Integration

### Essential VS Code Extensions
- **Python**: `ms-python.python` - Core Python support
- **Black Formatter**: `ms-python.black-formatter` - Code formatting
- **Ruff**: `charliermarsh.ruff` - Fast Python linter
- **Mypy**: `ms-python.mypy-type-checker` - Type checking
- **REST Client**: `humao.rest-client` - API testing

### Optimal Settings
```json
{
  "editor.formatOnSave": true,
  "python.defaultInterpreterPath": "/usr/local/bin/python",
  "python.linting.enabled": true,
  "python.testing.pytestEnabled": true,
  "terminal.integrated.defaultProfile.linux": "bash"
}
```

## Docker-in-Docker Considerations

### Network Access Requirements
- The fastapi-tmux project may need to run Docker containers
- Claude Code firewall restricts network access by default
- Configure allowed domains and IP ranges as needed

### Required Capabilities
```json
"runArgs": [
  "--cap-add=NET_ADMIN",
  "--cap-add=NET_RAW",
  "--privileged"  // If Docker-in-Docker is needed
]
```

### Volume Mounts for Docker
```json
"mounts": [
  "source=/var/run/docker.sock,target=/var/run/docker.sock,type=bind"
]
```

## Practical Implementation

### Recommended Directory Structure
```
/workspaces/fastapi-tmux/
├── .devcontainer/
│   ├── devcontainer.json
│   ├── Dockerfile
│   └── init-firewall.sh
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── tmux_manager.py
├── tests/
├── requirements.txt
└── README.md
```

### Next Steps
1. Create a basic FastAPI application structure
2. Add requirements.txt with FastAPI, uvicorn, and tmux dependencies
3. Set up devcontainer configuration files
4. Configure tmux integration for the containerized environment

## Key Benefits
- Consistent development environment across all developers
- Secure, isolated environment with Claude Code integration
- Pre-configured with all necessary tools and extensions
- Proper tmux and FastAPI development setup out of the box
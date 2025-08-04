# Environment Variables Reference

This document provides a comprehensive reference for all environment variables used by FastAPI-Tmux.

## Table of Contents

- [Authentication](#authentication)
- [Network Configuration](#network-configuration)
- [GitHub Codespaces](#github-codespaces)
- [Server Configuration](#server-configuration)
- [Tmux Configuration](#tmux-configuration)
- [Docker Configuration](#docker-configuration)
- [Security Best Practices](#security-best-practices)

## Authentication

### API_KEY

**Required**: Yes (for production)  
**Default**: `default-api-key`  
**Description**: API key for authenticating REST API requests  
**Usage**: Required in Authorization header for all `/session` endpoints  

```bash
# Generate a secure key
openssl rand -hex 32

# Set in environment
export API_KEY="your-secure-32-character-key"

# Use in requests
curl -H "Authorization: Bearer your-secure-32-character-key" http://localhost:8000/session
```

### DEFAULT_API_KEY

**Required**: No  
**Default**: `default-mcp-key`  
**Description**: Default API key for MCP (Model Context Protocol) endpoints  
**Usage**: Used by MCP clients like Claude Desktop and Claude Code  

```bash
# Set a custom MCP key
export DEFAULT_API_KEY="your-mcp-api-key"
```

### ANTHROPIC_API_KEY

**Required**: No (Yes if using Claude CLI)  
**Default**: None  
**Description**: API key for Anthropic's Claude API  
**Usage**: Required for Claude CLI functionality in tmux sessions  

```bash
# Get from https://console.anthropic.com/
export ANTHROPIC_API_KEY="sk-ant-..."
```

## Network Configuration

### ALLOWED_ORIGINS

**Required**: No  
**Default**: `*` (all origins)  
**Description**: CORS allowed origins  
**Usage**: Comma-separated list of allowed origins  

```bash
# Development (allow all)
export ALLOWED_ORIGINS="*"

# Production (specific origins)
export ALLOWED_ORIGINS="https://app.example.com,https://web.example.com"

# GitHub Codespaces
export ALLOWED_ORIGINS="https://*.app.github.dev"
```

### HOST

**Required**: No  
**Default**: `0.0.0.0`  
**Description**: Server bind address  
**Usage**: Used by uvicorn server  

```bash
# Listen on all interfaces
export HOST="0.0.0.0"

# Listen on localhost only
export HOST="127.0.0.1"
```

### PORT

**Required**: No  
**Default**: `8000`  
**Description**: Server port  
**Usage**: Port for FastAPI server  

```bash
# Custom port
export PORT="8080"
```

## GitHub Codespaces

These variables are automatically set by GitHub Codespaces:

### CODESPACES

**Set by**: GitHub Codespaces  
**Value**: `"true"` when running in Codespaces  
**Description**: Indicates running in GitHub Codespaces environment  

### CODESPACE_NAME

**Set by**: GitHub Codespaces  
**Value**: Unique codespace identifier  
**Description**: Name of the current codespace  
**Example**: `"literate-space-pancake-123abc"`

### GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN

**Set by**: GitHub Codespaces  
**Value**: `"app.github.dev"`  
**Description**: Domain for port forwarding URLs  

### Usage in Application

The application automatically detects Codespaces and configures:
- Proxy headers for proper URL handling
- Base path for API routes
- Connection URLs in startup messages

## Server Configuration

### LOG_LEVEL

**Required**: No  
**Default**: `"info"`  
**Description**: Logging level for the application  
**Options**: `debug`, `info`, `warning`, `error`, `critical`  

```bash
# Development
export LOG_LEVEL="debug"

# Production
export LOG_LEVEL="warning"
```

### PYTHONUNBUFFERED

**Required**: No  
**Default**: `"1"`  
**Description**: Disable Python output buffering  
**Usage**: Ensures real-time log output  

```bash
export PYTHONUNBUFFERED=1
```

## Tmux Configuration

### DEFAULT_COMMAND

**Required**: No  
**Default**: `"claude"`  
**Description**: Default command for new tmux sessions  

```bash
# Use bash as default
export DEFAULT_COMMAND="bash"

# Use Python REPL
export DEFAULT_COMMAND="python"

# Use custom shell
export DEFAULT_COMMAND="zsh"
```

### MAX_SESSIONS

**Required**: No  
**Default**: `10`  
**Description**: Maximum concurrent tmux sessions  

```bash
# Allow more sessions
export MAX_SESSIONS=20

# Restrict sessions
export MAX_SESSIONS=5
```

### SESSION_TIMEOUT

**Required**: No  
**Default**: `3600` (1 hour)  
**Description**: Session idle timeout in seconds  

```bash
# 30 minutes
export SESSION_TIMEOUT=1800

# No timeout
export SESSION_TIMEOUT=0

# 2 hours
export SESSION_TIMEOUT=7200
```

### TMUX_TMPDIR

**Required**: No  
**Default**: `/tmp`  
**Description**: Temporary directory for tmux sockets  

```bash
# Custom tmux socket directory
export TMUX_TMPDIR="/var/run/tmux"
```

## Docker Configuration

### USERNAME

**Required**: No  
**Default**: `appuser`  
**Description**: Username for container user  
**Usage**: Build-time argument  

```bash
# Build with custom username
docker build --build-arg USERNAME=myuser -t fastapi-tmux .
```

### USER_UID

**Required**: No  
**Default**: `1000`  
**Description**: User ID for container user  
**Usage**: Should match host user for volume permissions  

```bash
# Match host user ID
docker build --build-arg USER_UID=$(id -u) -t fastapi-tmux .
```

### USER_GID

**Required**: No  
**Default**: `1000`  
**Description**: Group ID for container user  

```bash
# Match host group ID
docker build --build-arg USER_GID=$(id -g) -t fastapi-tmux .
```

## Environment File Examples

### Development (.env.development)

```bash
# Development configuration
API_KEY=dev-api-key
DEFAULT_API_KEY=dev-mcp-key
ALLOWED_ORIGINS=*
LOG_LEVEL=debug
MAX_SESSIONS=20
SESSION_TIMEOUT=0
```

### Production (.env.production)

```bash
# Production configuration
API_KEY=your-secure-production-key-32chars
DEFAULT_API_KEY=your-secure-mcp-key-32chars
ANTHROPIC_API_KEY=sk-ant-production-key
ALLOWED_ORIGINS=https://app.mycompany.com,https://api.mycompany.com
LOG_LEVEL=warning
MAX_SESSIONS=50
SESSION_TIMEOUT=3600
```

### GitHub Codespaces (.env.codespaces)

```bash
# Codespaces configuration
API_KEY=${CODESPACES_SECRET_API_KEY}
DEFAULT_API_KEY=${CODESPACES_SECRET_MCP_KEY}
ANTHROPIC_API_KEY=${CODESPACES_SECRET_ANTHROPIC_KEY}
ALLOWED_ORIGINS=https://*.app.github.dev
LOG_LEVEL=info
```

## Docker Compose Override

Create `docker-compose.override.yml` for local overrides:

```yaml
version: '3.8'

services:
  tmux-api:
    environment:
      - API_KEY=local-dev-key
      - LOG_LEVEL=debug
      - MAX_SESSIONS=5
    volumes:
      - ./local-data:/data
```

## Security Best Practices

### 1. API Key Generation

Always use strong, random API keys:

```bash
# Generate secure keys
openssl rand -hex 32

# Or use Python
python -c "import secrets; print(secrets.token_hex(32))"

# Or use uuidgen
uuidgen | tr -d '-' | tr '[:upper:]' '[:lower:]'
```

### 2. Environment Variable Storage

**DO NOT**:
- Commit `.env` files to version control
- Use default keys in production
- Share API keys in documentation

**DO**:
- Use `.env.example` for documentation
- Store production keys in secure vaults
- Use GitHub Codespaces secrets
- Rotate keys regularly

### 3. GitHub Codespaces Secrets

Set secrets in GitHub:

1. Go to Settings → Codespaces → Secrets
2. Add secrets:
   - `API_KEY`
   - `DEFAULT_API_KEY`
   - `ANTHROPIC_API_KEY`
3. Reference in code: `${CODESPACES_SECRET_NAME}`

### 4. Docker Secrets

For production Docker deployments:

```yaml
version: '3.8'

secrets:
  api_key:
    external: true
  anthropic_key:
    external: true

services:
  tmux-api:
    secrets:
      - api_key
      - anthropic_key
    environment:
      - API_KEY_FILE=/run/secrets/api_key
      - ANTHROPIC_API_KEY_FILE=/run/secrets/anthropic_key
```

### 5. Kubernetes Secrets

For Kubernetes deployments:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: fastapi-tmux-secrets
type: Opaque
stringData:
  api-key: "your-secure-api-key"
  mcp-key: "your-secure-mcp-key"
  anthropic-key: "your-anthropic-key"
```

## Troubleshooting

### Check Current Environment

```bash
# Show all environment variables
env | grep -E "(API_KEY|ALLOWED_ORIGINS|CODESPACES)"

# Check specific variable
echo $API_KEY

# In running container
docker exec fastapi-tmux env | sort
```

### Common Issues

**"Unauthorized" errors**:
- Check `API_KEY` is set correctly
- Verify Authorization header format
- Ensure key matches between client and server

**CORS errors**:
- Check `ALLOWED_ORIGINS` includes your domain
- Use `*` for development testing
- Include protocol (https://) in origins

**Codespaces connection issues**:
- Verify port 8000 is set to public
- Check `CODESPACES` environment variable
- Ensure proper proxy headers are enabled

## Additional Resources

- [Docker Environment Variables](https://docs.docker.com/compose/environment-variables/)
- [GitHub Codespaces Secrets](https://docs.github.com/en/codespaces/managing-your-codespaces/managing-encrypted-secrets-for-your-codespaces)
- [FastAPI Settings Management](https://fastapi.tiangolo.com/advanced/settings/)
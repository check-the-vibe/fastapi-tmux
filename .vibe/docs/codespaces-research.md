# GitHub Codespaces Integration Research

## Overview

This document provides comprehensive research on GitHub Codespaces integration patterns for the fastapi-tmux project, covering detection, port forwarding, authentication, and best practices for 2025.

## Environment Variables for Detection

### Core Codespace Detection Variables

1. **CODESPACES** - Always set to `"true"` while in a codespace environment
   - Use: `os.getenv("CODESPACES", "false").lower() == "true"`
   - Primary detection method for codespace environments

2. **CODESPACE_NAME** - The unique name of the codespace
   - Example: `octocat-literate-space-parakeet-mld5`
   - Use: `os.getenv("CODESPACE_NAME")`

3. **GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN** - Domain for forwarded ports
   - Current value: `app.github.dev` (updated from `preview.app.github.dev`)
   - Use: `os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "")`
   - Critical for proper URL generation in proxied environments

### Complete Environment Variables List

GitHub automatically sets these environment variables in every codespace:

- **CODESPACE_NAME**: Unique codespace identifier
- **CODESPACES**: Always `"true"` in codespace environments
- **GIT_COMMITTER_EMAIL**: Email for Git commits
- **GIT_COMMITTER_NAME**: Name for Git commits
- **GITHUB_API_URL**: GitHub API URL (`https://api.github.com`)
- **GITHUB_GRAPHQL_URL**: GraphQL API URL (`https://api.github.com/graphql`)
- **GITHUB_REPOSITORY**: Repository name (`owner/repo`)
- **GITHUB_SERVER_URL**: GitHub server URL (`https://github.com`)
- **GITHUB_TOKEN**: Authentication token for API calls
- **GITHUB_USER**: Username who created the codespace

## Port Forwarding Best Practices

### Current Implementation Analysis

Our project already implements basic Codespaces support:

```python
# From app/main.py
if os.getenv("CODESPACES", "false").lower() == "true":
    app.root_path = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "")
```

```bash
# From entrypoint.sh
if [ "$CODESPACES" = "true" ]; then
    echo "Running in GitHub Codespaces - enabling proxy headers"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'
else
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000
fi
```

### Port Forwarding URL Patterns

Codespaces URLs follow these patterns:
- Codespace UI: `https://repo-owner-repo-hash.github.dev/`
- Forwarded ports: `https://repo-owner-repo-hash-port.app.github.dev/`

### Best Practices for Port Forwarding

1. **Use Environment Variables**: Always use `GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN` instead of hardcoding domains
2. **Enable Proxy Headers**: Use `--proxy-headers` and `--forwarded-allow-ips='*'` with uvicorn
3. **Set Root Path**: Configure `app.root_path` for proper URL generation
4. **Trust All Hosts**: Use `TrustedHostMiddleware` with `allowed_hosts=["*"]` in development

## devcontainer.json Configuration

### Current Configuration Analysis

```json
{
  "name": "Vibe Sessions",
  "dockerFile": "../Dockerfile",
  "context": "..",
  "forwardPorts": [8000],
  "postStartCommand": "/entrypoint.sh",
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.vscode-pylance"
      ]
    }
  },
  "remoteUser": "appuser"
}
```

### Enhanced Configuration Recommendations

```json
{
  "name": "Vibe Sessions",
  "dockerFile": "../Dockerfile",
  "context": "..",
  
  // Port forwarding configuration
  "forwardPorts": [8000],
  "portsAttributes": {
    "8000": {
      "label": "FastAPI Server",
      "onAutoForward": "notify"
    }
  },
  "otherPortsAttributes": {
    "onAutoForward": "ignore"
  },
  
  // Lifecycle commands
  "postStartCommand": "/entrypoint.sh",
  "postCreateCommand": "echo 'Codespace setup complete'",
  
  // Environment variables for API keys
  "remoteEnv": {
    "ANTHROPIC_API_KEY": "${localEnv:ANTHROPIC_API_KEY}",
    "MCP_API_KEY": "${localEnv:MCP_API_KEY}"
  },
  
  // VS Code customizations
  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.vscode-pylance",
        "ms-python.black-formatter",
        "charliermarsh.ruff"
      ]
    }
  },
  
  "remoteUser": "appuser"
}
```

## Authentication and API Keys

### GitHub Codespaces Secrets

API keys should be stored as Codespace secrets and accessed via `localEnv`:

```json
{
  "remoteEnv": {
    "ANTHROPIC_API_KEY": "${localEnv:ANTHROPIC_API_KEY}",
    "MCP_API_KEY": "${localEnv:MCP_API_KEY}",
    "OPENAI_API_KEY": "${localEnv:OPENAI_API_KEY}"
  }
}
```

### Setting Up Secrets

1. Navigate to repository Settings → Secrets and variables → Codespaces
2. Add repository secrets or user secrets
3. Reference in devcontainer.json using `${localEnv:SECRET_NAME}`

### Default Authentication

For development, provide default API keys with clear instructions:

```python
# Recommended pattern for API key handling
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "sk-ant-dev-default-key-for-testing")
if ANTHROPIC_API_KEY == "sk-ant-dev-default-key-for-testing":
    logger.warning("Using default API key - set ANTHROPIC_API_KEY secret for production")
```

## Startup Scripts and Entrypoints

### Current Implementation

The project uses `/entrypoint.sh` as the startup script with Codespaces detection:

1. Starts tmux server
2. Detects Codespaces environment
3. Launches FastAPI with appropriate flags

### Enhanced Startup Script Recommendations

```bash
#!/bin/bash
set -e

echo "🚀 Starting Vibe Sessions in $([ "$CODESPACES" = "true" ] && echo "GitHub Codespaces" || echo "local environment")"

# Start tmux server
tmux start-server
echo "✅ tmux server started"

# Set up environment for Codespaces
if [ "$CODESPACES" = "true" ]; then
    echo "🔧 Configuring for GitHub Codespaces..."
    
    # Display important URLs
    echo "📍 Codespace URL: https://$CODESPACE_NAME.github.dev"
    echo "🌐 API will be available at: https://$CODESPACE_NAME-8000.app.github.dev"
    
    # Check for required API keys
    if [ -z "$ANTHROPIC_API_KEY" ]; then
        echo "⚠️  ANTHROPIC_API_KEY not set - using default test key"
    fi
    
    # Start with proxy headers
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'
else
    echo "🏠 Running in local environment"
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000
fi
```

## Port Visibility Configuration

### Current Limitations (2025)

- Port visibility (public/private/org) cannot be set via devcontainer.json
- This remains a requested feature not yet implemented
- Default behavior: all ports are private and require manual visibility changes

### Workaround for Public Access

Users must manually change port visibility through the Codespaces UI:
1. Go to the Ports tab in VS Code
2. Right-click on port 8000
3. Change visibility to "Public" if needed

## FastAPI-Specific Configuration

### Proxy Headers Configuration

```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware

# Add trusted host middleware for proxy environments
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Allow all hosts in development
)

# Configure root path for Codespaces
if os.getenv("CODESPACES", "false").lower() == "true":
    codespace_name = os.getenv("CODESPACE_NAME", "")
    port_domain = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    app.root_path = f"https://{codespace_name}-8000.{port_domain}"
```

### CORS Configuration for Codespaces

```python
# Enhanced CORS for Codespaces
def get_allowed_origins():
    origins = ["*"]  # Default to allow all in development
    
    if os.getenv("CODESPACES") == "true":
        codespace_name = os.getenv("CODESPACE_NAME", "")
        port_domain = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
        
        # Add specific Codespaces URLs
        origins.extend([
            f"https://{codespace_name}.github.dev",
            f"https://{codespace_name}-8000.{port_domain}",
            f"https://{codespace_name}-3000.{port_domain}",  # For frontend
        ])
    
    return origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
```

## MCP Client Integration

### Codespaces-Specific MCP Configuration

For MCP clients connecting to Codespaces:

```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "command": "node",
      "args": ["path/to/mcp-client.js"],
      "env": {
        "API_BASE_URL": "https://CODESPACE_NAME-8000.app.github.dev",
        "API_KEY": "your-api-key"
      }
    }
  }
}
```

### Dynamic URL Generation

```python
def get_base_url():
    if os.getenv("CODESPACES") == "true":
        codespace_name = os.getenv("CODESPACE_NAME", "")
        port_domain = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
        return f"https://{codespace_name}-8000.{port_domain}"
    return "http://localhost:8000"
```

## Testing and Validation

### Environment Detection Tests

```python
import os

def test_codespace_detection():
    is_codespace = os.getenv("CODESPACES", "false").lower() == "true"
    if is_codespace:
        assert os.getenv("CODESPACE_NAME") is not None
        assert os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN") is not None
        print(f"✅ Running in Codespace: {os.getenv('CODESPACE_NAME')}")
    else:
        print("ℹ️  Running in local environment")
```

### Port Forwarding Validation

```python
def validate_port_forwarding():
    if os.getenv("CODESPACES") == "true":
        base_url = get_base_url()
        print(f"🌐 API should be accessible at: {base_url}")
        print(f"📖 OpenAPI docs: {base_url}/docs")
        print(f"🔧 Health check: {base_url}/")
```

## User Instructions

### For Claude Desktop/Code Users

1. **Setup Codespace Secrets**:
   - Go to repository Settings → Codespaces → Secrets
   - Add `ANTHROPIC_API_KEY` with your Claude API key

2. **Launch Codespace**:
   - Click "Code" → "Create codespace on main"
   - Wait for setup to complete

3. **Access the API**:
   - API will be available at: `https://YOUR-CODESPACE-NAME-8000.app.github.dev`
   - OpenAPI docs: Add `/docs` to the URL

4. **Make Port Public** (if needed):
   - Go to Ports tab in VS Code
   - Right-click port 8000 → Change Port Visibility → Public

### For MCP Client Integration

1. Configure MCP client with the Codespace URL
2. Use the provided API key from secrets
3. Test connection with the health endpoint

## Implementation Checklist

- [x] Basic Codespaces detection in FastAPI app
- [x] Proxy headers support in entrypoint script
- [x] Port forwarding configuration in devcontainer.json
- [ ] Enhanced startup script with better logging
- [ ] Dynamic CORS configuration for Codespaces URLs
- [ ] API key validation and default handling
- [ ] User documentation for Codespaces setup
- [ ] MCP client configuration examples
- [ ] Automated port visibility instructions

## Future Considerations

1. **Port Visibility API**: Monitor for GitHub's implementation of programmatic port visibility control
2. **Custom Domains**: Consider support for custom domain configuration
3. **Multi-Port Applications**: Plan for applications requiring multiple forwarded ports
4. **Security Hardening**: Implement proper authentication for public-facing instances
5. **Monitoring**: Add health checks and monitoring for Codespace deployments

## References

- [GitHub Codespaces Documentation](https://docs.github.com/en/codespaces)
- [Default Environment Variables](https://docs.github.com/en/codespaces/developing-in-a-codespace/default-environment-variables-for-your-codespace)
- [Dev Container Reference](https://containers.dev/implementors/json_reference/)
- [Port Forwarding Troubleshooting](https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-port-forwarding-for-github-codespaces)
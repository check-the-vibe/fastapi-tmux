# VSCode MCP Extension Integration Guide

This guide explains how to integrate FastAPI-Tmux with Visual Studio Code using MCP (Model Context Protocol) extensions.

## Overview

VSCode can connect to FastAPI-Tmux through MCP extensions, enabling you to:
- Control terminal sessions directly from VSCode
- Integrate with AI coding assistants
- Manage remote development environments
- Automate development workflows

## Prerequisites

1. Visual Studio Code installed
2. MCP extension for VSCode (when available)
3. FastAPI-Tmux server running
4. API key for authentication

## Installation

### 1. Install MCP Extension

Search for and install an MCP-compatible extension from the VSCode marketplace:
- Open VSCode
- Go to Extensions (Ctrl+Shift+X / Cmd+Shift+X)
- Search for "MCP" or "Model Context Protocol"
- Install the appropriate extension

### 2. Configure MCP Connection

#### Option A: VSCode Settings (settings.json)

1. Open VSCode settings (Ctrl+, / Cmd+,)
2. Click the "Open Settings (JSON)" icon
3. Add the following configuration:

```json
{
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "https://<your-server>/mcp/sse",
      "apiKey": "<your-api-key>",
      "name": "FastAPI Tmux",
      "description": "Terminal session management"
    }
  }
}
```

#### Option B: Workspace Configuration

For project-specific configuration, create `.vscode/settings.json`:

```json
{
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "${env:TMUX_SERVER_URL}/mcp/sse",
      "apiKey": "${env:TMUX_API_KEY}",
      "name": "Project Tmux Server"
    }
  }
}
```

#### Option C: User Configuration

For global configuration across all projects:

```json
{
  "mcp.servers": {
    "fastapi-tmux-local": {
      "endpoint": "http://localhost:8000/mcp/sse",
      "apiKey": "default-mcp-key",
      "name": "Local Tmux"
    },
    "fastapi-tmux-codespaces": {
      "endpoint": "https://${env:CODESPACE_NAME}-8000.${env:GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/mcp/sse",
      "apiKey": "${env:DEFAULT_API_KEY}",
      "name": "Codespaces Tmux",
      "enabled": "${env:CODESPACES}"
    }
  }
}
```

## Usage

### Command Palette Integration

Access FastAPI-Tmux commands through VSCode's command palette:

1. Open Command Palette (Ctrl+Shift+P / Cmd+Shift+P)
2. Type "MCP" to see available commands
3. Select the FastAPI-Tmux server
4. Choose an action

### Available Actions

#### Session Management
- **Create Session**: Start a new tmux session
- **List Sessions**: View all active sessions
- **Delete Session**: Remove a session
- **Rename Session**: Change session name

#### Interaction
- **Send Command**: Execute commands in a session
- **Get Output**: Retrieve session output
- **Clear Buffer**: Clear session history
- **Attach Session**: Open terminal to session

### Keybindings

Add custom keybindings in `keybindings.json`:

```json
[
  {
    "key": "ctrl+shift+t ctrl+n",
    "command": "mcp.createSession",
    "when": "!terminalFocus"
  },
  {
    "key": "ctrl+shift+t ctrl+l",
    "command": "mcp.listSessions",
    "when": "!terminalFocus"
  },
  {
    "key": "ctrl+shift+t ctrl+s",
    "command": "mcp.sendToSession",
    "when": "!terminalFocus"
  }
]
```

## Integration Examples

### Task Runner Integration

Create tasks in `.vscode/tasks.json`:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Start Dev Server",
      "type": "mcp",
      "server": "fastapi-tmux",
      "command": "create_session",
      "args": {
        "name": "dev-server",
        "command": "npm run dev"
      },
      "problemMatcher": []
    },
    {
      "label": "Run Tests",
      "type": "mcp",
      "server": "fastapi-tmux",
      "command": "send_keys_to_session",
      "args": {
        "name": "test-runner",
        "keys": "npm test",
        "enter": true
      },
      "dependsOn": ["Create Test Session"]
    }
  ]
}
```

### Launch Configuration

Integrate with debugging in `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Debug with Tmux",
      "type": "node",
      "request": "launch",
      "program": "${workspaceFolder}/index.js",
      "preLaunchTask": "Start Dev Server",
      "postDebugTask": "Stop Dev Server",
      "env": {
        "TMUX_SESSION": "debug-session"
      }
    }
  ]
}
```

### Status Bar Integration

The extension may add status bar items showing:
- Active sessions count
- Current session name
- Server connection status

## Workspace Features

### Multi-Root Workspaces

Configure different servers per workspace folder:

```json
{
  "folders": [
    {
      "path": "frontend",
      "mcp.servers": {
        "fastapi-tmux": {
          "endpoint": "http://localhost:8000/mcp/sse",
          "apiKey": "frontend-key"
        }
      }
    },
    {
      "path": "backend",
      "mcp.servers": {
        "fastapi-tmux": {
          "endpoint": "http://localhost:8001/mcp/sse",
          "apiKey": "backend-key"
        }
      }
    }
  ]
}
```

### Remote Development

For VSCode Remote Development:

```json
{
  "remote.SSH.defaultExtensions": [
    "mcp-extension-id"
  ],
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "http://localhost:8000/mcp/sse",
      "apiKey": "${env:REMOTE_TMUX_KEY}"
    }
  }
}
```

## AI Assistant Integration

### GitHub Copilot

Configure Copilot to use tmux sessions:

```json
{
  "github.copilot.advanced": {
    "mcp.servers": ["fastapi-tmux"]
  }
}
```

### Continue.dev

For Continue.dev integration:

```json
{
  "continue.servers": {
    "fastapi-tmux": {
      "type": "mcp",
      "endpoint": "https://your-server/mcp/sse",
      "apiKey": "your-api-key"
    }
  }
}
```

## Terminal Integration

### Integrated Terminal

Link VSCode terminal to tmux sessions:

```json
{
  "terminal.integrated.profiles.linux": {
    "tmux-session": {
      "path": "tmux",
      "args": ["attach-session", "-t", "${input:sessionName}"]
    }
  }
}
```

### Terminal Tasks

Automatic session creation for terminals:

```json
{
  "terminal.integrated.automationShell.linux": "/bin/bash",
  "terminal.integrated.env.linux": {
    "TMUX_AUTO_CREATE": "true",
    "TMUX_SERVER": "http://localhost:8000"
  }
}
```

## Debugging & Troubleshooting

### Enable Debug Logging

```json
{
  "mcp.logLevel": "debug",
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "http://localhost:8000/mcp/sse",
      "apiKey": "default-mcp-key",
      "debug": true
    }
  }
}
```

### View Logs

1. Open Output panel (View → Output)
2. Select "MCP" from dropdown
3. Check for connection errors

### Common Issues

**"Server not found"**
- Verify endpoint URL
- Check network connectivity
- Ensure server is running

**"Authentication failed"**
- Verify API key
- Check authorization header format
- Confirm key matches server config

**"No response from server"**
- Check SSE endpoint compatibility
- Verify CORS settings
- Test with curl command

### Test Connection

Use VSCode's built-in terminal:

```bash
# Test SSE endpoint
curl -N -H "Accept: text/event-stream" \
     -H "Authorization: Bearer your-api-key" \
     http://localhost:8000/mcp/sse

# Test regular endpoint
curl -H "Authorization: Bearer your-api-key" \
     http://localhost:8000/
```

## Advanced Configuration

### Conditional Activation

Enable server based on environment:

```json
{
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "http://localhost:8000/mcp/sse",
      "apiKey": "default-mcp-key",
      "enabled": "${workspaceFolder:hasFile:.use-tmux}"
    }
  }
}
```

### Multiple Environments

```json
{
  "mcp.profiles": {
    "development": {
      "fastapi-tmux": {
        "endpoint": "http://localhost:8000/mcp/sse",
        "apiKey": "dev-key"
      }
    },
    "staging": {
      "fastapi-tmux": {
        "endpoint": "https://staging.example.com/mcp/sse",
        "apiKey": "${env:STAGING_KEY}"
      }
    },
    "production": {
      "fastapi-tmux": {
        "endpoint": "https://api.example.com/mcp/sse",
        "apiKey": "${env:PROD_KEY}"
      }
    }
  },
  "mcp.activeProfile": "development"
}
```

### Custom Commands

Register custom commands:

```json
{
  "mcp.customCommands": [
    {
      "id": "fastapi-tmux.setupProject",
      "title": "Setup Project Environment",
      "server": "fastapi-tmux",
      "commands": [
        {
          "tool": "create_session",
          "args": { "name": "setup", "command": "bash" }
        },
        {
          "tool": "send_keys_to_session",
          "args": {
            "name": "setup",
            "keys": "npm install && npm run build",
            "enter": true
          }
        }
      ]
    }
  ]
}
```

## Best Practices

1. **Security**: Store API keys in environment variables or VSCode's secret storage
2. **Organization**: Use consistent session naming conventions
3. **Cleanup**: Implement session cleanup in task definitions
4. **Documentation**: Document your MCP configuration in project README
5. **Version Control**: Don't commit sensitive API keys to repositories

## Resources

- [VSCode Extension API](https://code.visualstudio.com/api)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [FastAPI-Tmux Documentation](/README.md)
- [Example Configurations](https://github.com/yourusername/fastapi-tmux/examples/vscode)
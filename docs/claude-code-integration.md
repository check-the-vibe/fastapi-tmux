# Claude Code Integration Guide

This guide explains how to integrate FastAPI-Tmux with Claude Code (Anthropic's CLI tool) using the MCP (Model Context Protocol) server.

## Overview

Claude Code can connect to FastAPI-Tmux via MCP to programmatically control tmux sessions. This enables Claude to:
- Create and manage coding sessions
- Execute commands in isolated environments
- Retrieve terminal output
- Interact with development tools

## Prerequisites

1. FastAPI-Tmux server running (locally or in GitHub Codespaces)
2. Claude Code installed on your machine
3. API key configured for the MCP server

## Configuration

### 1. Create MCP Configuration File

Create or update `.claude/mcp.json` in your project directory:

```json
{
  "servers": {
    "fastapi-tmux": {
      "url": "https://<your-server>/mcp/sse",
      "headers": {
        "Authorization": "Bearer <your-api-key>"
      },
      "description": "Control tmux sessions for coding environments"
    }
  }
}
```

Replace:
- `<your-server>` with your server URL (e.g., `your-codespace-8000.app.github.dev`)
- `<your-api-key>` with your DEFAULT_API_KEY (default: `default-mcp-key`)

### 2. GitHub Codespaces Configuration

If using GitHub Codespaces:

```json
{
  "servers": {
    "fastapi-tmux": {
      "url": "https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/mcp/sse",
      "headers": {
        "Authorization": "Bearer ${DEFAULT_API_KEY}"
      }
    }
  }
}
```

### 3. Local Development Configuration

For local development:

```json
{
  "servers": {
    "fastapi-tmux": {
      "url": "http://localhost:8000/mcp/sse",
      "headers": {
        "Authorization": "Bearer default-mcp-key"
      }
    }
  }
}
```

## Available Tools

Claude Code can use these tools through MCP:

### get_status
Check the container and tmux server status.
```
Tool: get_status
No parameters required
```

### list_sessions
List all active tmux sessions.
```
Tool: list_sessions
No parameters required
```

### create_session
Create a new tmux session with optional command.
```
Tool: create_session
Parameters:
- name (optional): Session name
- command (optional): Command to run (defaults to "claude")
```

### get_session_output
Retrieve terminal output from a session.
```
Tool: get_session_output
Parameters:
- name: Session name (required)
- lines: Number of lines to retrieve (default: 100)
```

### send_keys_to_session
Send keyboard input to a session.
```
Tool: send_keys_to_session
Parameters:
- name: Session name (required)
- keys: Text to send (required)
- enter: Send Enter key after text (default: true)
```

### delete_session
Delete a tmux session.
```
Tool: delete_session
Parameters:
- name: Session name (required)
```

## Usage Examples

### Basic Workflow

1. **Check server status:**
   ```
   Claude, use the fastapi-tmux server to check its status
   ```

2. **Create a development session:**
   ```
   Claude, create a new tmux session called "dev" using the fastapi-tmux server
   ```

3. **Run commands:**
   ```
   Claude, send "ls -la" to the "dev" session
   ```

4. **Get output:**
   ```
   Claude, show me the last 50 lines from the "dev" session
   ```

### Advanced Examples

**Setting up a Python project:**
```
Claude, using the fastapi-tmux server:
1. Create a session called "python-project"
2. Send "python -m venv venv" to create a virtual environment
3. Send "source venv/bin/activate" to activate it
4. Send "pip install fastapi uvicorn" to install dependencies
5. Show me the output
```

**Running tests:**
```
Claude, in the "test-session":
1. Send "pytest tests/ -v"
2. Wait 5 seconds
3. Get the last 100 lines of output
```

## Troubleshooting

### Connection Issues

1. **Verify server is running:**
   ```bash
   curl -H "Authorization: Bearer your-api-key" https://your-server/
   ```

2. **Check MCP configuration:**
   ```bash
   cat .claude/mcp.json
   ```

3. **Test SSE endpoint:**
   ```bash
   curl -H "Accept: text/event-stream" \
        -H "Authorization: Bearer your-api-key" \
        https://your-server/mcp/sse
   ```

### Common Errors

- **401 Unauthorized**: Check your API key in the Authorization header
- **Connection refused**: Ensure the server is running and accessible
- **Port not public**: In Codespaces, make sure port 8000 is set to public visibility

### Debug Mode

Enable debug logging in Claude Code:
```bash
export CLAUDE_DEBUG=1
claude
```

## Best Practices

1. **Session Naming**: Use descriptive names for sessions (e.g., "frontend-dev", "api-tests")

2. **Clean Up**: Always delete sessions when done:
   ```
   Claude, delete all sessions starting with "test-"
   ```

3. **Output Management**: Retrieve output periodically for long-running commands

4. **Error Handling**: Check session output after commands to verify success

## Security Considerations

1. **API Keys**: Store API keys in environment variables or secure vaults
2. **Network**: Use HTTPS in production environments
3. **Access Control**: Regularly rotate API keys
4. **Session Isolation**: Each session runs in an isolated tmux environment

## Integration with Projects

Add to your project's `.claude/instructions.md`:

```markdown
This project has a FastAPI-Tmux server available for managing coding sessions.
Use the MCP tools to create sessions, run commands, and get output.
The server is configured in .claude/mcp.json.
```

## Additional Resources

- [MCP Protocol Documentation](https://modelcontextprotocol.io/)
- [Claude Code Documentation](https://docs.anthropic.com/claude/docs/claude-code)
- [FastAPI-Tmux API Reference](/docs/api-reference.md)
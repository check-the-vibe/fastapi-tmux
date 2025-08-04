# Claude Desktop Integration Guide

This guide explains how to integrate FastAPI-Tmux with Claude Desktop application using the MCP (Model Context Protocol) server.

## Overview

Claude Desktop can connect to FastAPI-Tmux to provide powerful coding environment control directly from the desktop application. This enables you to:
- Manage multiple coding sessions from Claude Desktop
- Execute and monitor long-running processes
- Interact with development environments
- Maintain persistent terminal sessions

## Prerequisites

1. Claude Desktop application installed
2. FastAPI-Tmux server running (locally or in GitHub Codespaces)
3. API key for authentication

## Configuration

### 1. Open Claude Desktop Settings

1. Open Claude Desktop
2. Navigate to Settings → Developer → MCP Servers
3. Click "Add Server" or "Edit Configuration"

### 2. Add FastAPI-Tmux Server

Add the following configuration to your Claude Desktop MCP settings:

```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "url": "https://<your-server>/mcp/sse",
      "headers": {
        "Authorization": "Bearer <your-api-key>"
      },
      "name": "FastAPI Tmux Sessions",
      "description": "Control tmux-based coding environments"
    }
  }
}
```

### 3. Configuration Examples

#### GitHub Codespaces
```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "url": "https://my-codespace-8000.app.github.dev/mcp/sse",
      "headers": {
        "Authorization": "Bearer default-mcp-key"
      },
      "name": "Codespace Tmux Sessions"
    }
  }
}
```

#### Local Development
```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "url": "http://localhost:8000/mcp/sse",
      "headers": {
        "Authorization": "Bearer default-mcp-key"
      },
      "name": "Local Tmux Sessions"
    }
  }
}
```

#### Production Server
```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "url": "https://api.example.com/mcp/sse",
      "headers": {
        "Authorization": "Bearer your-secure-api-key"
      },
      "name": "Production Tmux Sessions"
    }
  }
}
```

## Using FastAPI-Tmux in Claude Desktop

### Available Commands

Once configured, you can use natural language to control tmux sessions:

1. **Status Check:**
   ```
   Check the status of the tmux server
   ```

2. **Session Management:**
   ```
   Create a new coding session called "webapp"
   List all active sessions
   Delete the session named "test"
   ```

3. **Command Execution:**
   ```
   Run "npm install" in the webapp session
   Execute "python app.py" in the backend session
   ```

4. **Output Retrieval:**
   ```
   Show me the output from the webapp session
   Get the last 200 lines from the test-runner session
   ```

### Workflow Examples

#### Web Development Project

```
1. Create a session called "frontend"
2. In the frontend session, run:
   - cd /workspace/my-app
   - npm install
   - npm run dev
3. Create another session called "backend"
4. In the backend session, run:
   - cd /workspace/api
   - python -m venv venv
   - source venv/bin/activate
   - pip install -r requirements.txt
   - uvicorn main:app --reload
5. Show me the output from both sessions
```

#### Running Tests

```
1. Create a session called "test-suite"
2. Navigate to the project directory
3. Run the test command: pytest -v
4. Monitor the output
5. When done, delete the test-suite session
```

#### Database Operations

```
1. Create a session called "database"
2. Start a PostgreSQL shell: psql -U myuser -d mydb
3. Run SQL commands
4. Get the query results
5. Keep the session for future queries
```

## Advanced Features

### Session Templates

You can ask Claude to create reusable session setups:

```
Create a Python development session template that:
1. Creates a virtual environment
2. Activates it
3. Installs common packages (black, pytest, mypy)
4. Sets up pre-commit hooks
```

### Monitoring Long-Running Processes

```
1. Start a build process in the "builder" session
2. Check the output every 30 seconds
3. Alert me when the build completes or fails
```

### Multi-Session Coordination

```
Coordinate between sessions:
1. In "app" session: start the application server
2. In "test" session: wait for server to be ready
3. In "test" session: run integration tests
4. Show results from both sessions
```

## Troubleshooting

### Connection Issues

1. **Test the connection:**
   Ask Claude: "Can you connect to the fastapi-tmux server?"

2. **Verify server status:**
   ```
   Use the fastapi-tmux server to check its status
   ```

3. **Check configuration:**
   - Ensure the URL is correct
   - Verify the API key is valid
   - Confirm the server is accessible

### Common Problems

**"Server not responding"**
- Check if the server is running
- Verify network connectivity
- Ensure correct URL in configuration

**"Authentication failed"**
- Verify the API key matches server configuration
- Check the Authorization header format

**"Session not found"**
- List all sessions to see available names
- Check for typos in session names

### Debug Information

Ask Claude to provide debug information:
```
Show me:
1. The current server status
2. All active sessions
3. Recent errors or issues
```

## Best Practices

### 1. Session Organization

- Use descriptive session names: `frontend-dev`, `api-server`, `db-migrations`
- Group related sessions with prefixes: `test-unit`, `test-integration`
- Clean up unused sessions regularly

### 2. Security

- Use strong API keys in production
- Rotate keys periodically
- Don't share API keys in public repositories

### 3. Resource Management

- Monitor active sessions
- Delete sessions when finished
- Set up automatic cleanup for temporary sessions

### 4. Error Handling

Always check command execution results:
```
1. Send command to session
2. Get output to verify success
3. Handle any errors appropriately
```

## Integration Tips

### Project-Specific Setup

Create a project initialization routine:
```
When I say "setup project X":
1. Create necessary sessions
2. Clone repositories
3. Install dependencies
4. Start services
5. Run initial tests
```

### Development Workflows

Define common workflows:
```
For "deploy to staging":
1. Run tests in test-session
2. Build in build-session
3. Deploy in deploy-session
4. Monitor logs in monitor-session
```

### Collaborative Development

Share session configurations with team:
```json
{
  "team-server": {
    "url": "https://team.example.com/mcp/sse",
    "headers": {
      "Authorization": "Bearer ${TEAM_API_KEY}"
    }
  }
}
```

## Examples Gallery

### Data Science Workflow
```
1. Create "jupyter" session
2. Start Jupyter notebook server
3. Create "data-processing" session
4. Run data pipeline scripts
5. Monitor both sessions
```

### DevOps Tasks
```
1. Create "docker" session for container management
2. Create "k8s" session for Kubernetes operations
3. Create "monitoring" session for logs
4. Coordinate deployments across sessions
```

### Full-Stack Development
```
1. "frontend": React development server
2. "backend": API server
3. "database": Database console
4. "redis": Redis CLI
5. Monitor all services simultaneously
```

## Additional Resources

- [MCP Protocol Documentation](https://modelcontextprotocol.io/)
- [Claude Desktop Documentation](https://support.anthropic.com/claude-desktop)
- [FastAPI-Tmux API Reference](/docs/api-reference.md)
- [Security Best Practices](/docs/security.md)
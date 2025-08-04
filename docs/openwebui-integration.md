# OpenWebUI Integration Guide

This guide explains how to integrate FastAPI-Tmux with OpenWebUI, enabling AI models to control terminal sessions through a web interface.

## Overview

OpenWebUI can use FastAPI-Tmux as a tool, allowing AI assistants to:
- Create and manage coding environments
- Execute commands and scripts
- Monitor process outputs
- Interact with development tools
- Provide real-time coding assistance

## Prerequisites

1. OpenWebUI instance running
2. FastAPI-Tmux server accessible from OpenWebUI
3. API key for authentication
4. OpenAPI specification file

## Quick Setup

### 1. Export OpenAPI Specification

First, get the OpenAPI spec from your FastAPI-Tmux server:

```bash
# From running server
curl https://your-server/openapi.json > fastapi-tmux-openapi.json

# Or use the export script
python export_openapi.py --url https://your-server --output fastapi-tmux-openapi.json
```

### 2. Import into OpenWebUI

1. Log in to OpenWebUI as an admin
2. Navigate to **Settings** → **Tools** → **Import Tool**
3. Click **"Import from OpenAPI"**
4. Upload `fastapi-tmux-openapi.json`
5. Configure the tool:
   - Name: `FastAPI-Tmux`
   - Base URL: `https://your-server`
   - Authentication: Bearer Token
   - API Key: Your API key

### 3. Enable for Models

1. Go to **Settings** → **Models**
2. Select the AI models you want to use
3. Enable the `FastAPI-Tmux` tool
4. Save settings

## Configuration Details

### Tool Configuration

When importing, OpenWebUI will create a tool configuration:

```yaml
name: FastAPI-Tmux
description: Terminal session management for coding environments
base_url: https://your-server
auth:
  type: bearer
  token: ${TMUX_API_KEY}
endpoints:
  - GET /
  - GET /session
  - POST /session
  - GET /session/{name}
  - POST /session/{name}
  - DELETE /session/{name}
```

### Environment Variables

Set these in OpenWebUI's environment:

```bash
TMUX_API_KEY=your-api-key
TMUX_SERVER_URL=https://your-server
```

### Custom Headers

If needed, add custom headers:

```json
{
  "headers": {
    "Authorization": "Bearer ${TMUX_API_KEY}",
    "X-Custom-Header": "value"
  }
}
```

## Usage Examples

### Basic Commands

Users can interact naturally with the AI:

**Creating a session:**
```
Create a new coding session called "python-dev"
```

**Running commands:**
```
In the python-dev session, run:
1. python -m venv venv
2. source venv/bin/activate
3. pip install fastapi uvicorn
```

**Getting output:**
```
Show me the output from the python-dev session
```

### Advanced Workflows

#### Full Stack Development

```
Help me set up a full-stack application:
1. Create a "frontend" session and set up a React app
2. Create a "backend" session and set up a FastAPI server
3. Create a "database" session and start PostgreSQL
4. Show me the status of all sessions
```

#### Testing and CI/CD

```
Run my test suite:
1. Create a "test-runner" session
2. Install test dependencies
3. Run pytest with coverage
4. Show me the test results
5. If tests pass, create a "deploy" session and run the deployment script
```

#### Data Analysis

```
Set up a Jupyter environment:
1. Create a "jupyter" session
2. Create a virtual environment
3. Install jupyter, pandas, matplotlib
4. Start Jupyter notebook server
5. Give me the access URL
```

## Tool Capabilities

### Session Management

The AI can perform these operations:

1. **Create Session**
   - Endpoint: `POST /session`
   - Creates new tmux session with optional command
   - Returns session details

2. **List Sessions**
   - Endpoint: `GET /session`
   - Shows all active sessions
   - Includes creation time and window count

3. **Delete Session**
   - Endpoint: `DELETE /session/{name}`
   - Terminates and removes session
   - Cleans up resources

### Command Execution

4. **Send Keys**
   - Endpoint: `POST /session/{name}`
   - Sends keyboard input to session
   - Supports multi-line commands

5. **Get Output**
   - Endpoint: `GET /session/{name}`
   - Retrieves terminal output
   - Configurable line count

### System Status

6. **Check Status**
   - Endpoint: `GET /`
   - Server health check
   - Shows tmux version and session count

## Prompt Engineering

### Effective Prompts

Help the AI understand your needs:

```
You have access to FastAPI-Tmux for managing terminal sessions.
Please:
1. Create a session called "dev"
2. Set up a Python project with pytest
3. Run the tests
4. Show me the results
```

### System Prompts

Configure OpenWebUI with helpful system prompts:

```
You have access to a terminal session management tool called FastAPI-Tmux.
You can create sessions, run commands, and get output.
Always check command results before proceeding.
Clean up sessions when tasks are complete.
```

### Tool Instructions

Add tool-specific instructions:

```
When using FastAPI-Tmux:
- Use descriptive session names
- Always retrieve output after commands
- Delete temporary sessions after use
- Group related commands together
```

## Integration Patterns

### 1. Project Templates

Create reusable project setups:

```yaml
templates:
  python-api:
    sessions:
      - name: api-dev
        command: cd /workspace && python -m venv venv
      - name: api-test
        command: cd /workspace && source venv/bin/activate
    setup_commands:
      - session: api-dev
        commands:
          - source venv/bin/activate
          - pip install fastapi uvicorn pytest
          - uvicorn main:app --reload
```

### 2. Monitoring Workflows

Set up continuous monitoring:

```
Monitor my application:
1. Create "app-monitor" session
2. Run: watch -n 5 'curl -s localhost:8000/health'
3. Create "log-monitor" session  
4. Run: tail -f /var/log/app.log
5. Check both sessions every minute and alert on errors
```

### 3. Build Pipelines

Automate build processes:

```
Build and deploy my app:
1. Create "build" session
2. Run build commands
3. Check for errors
4. If successful, create "deploy" session
5. Run deployment
6. Monitor deployment status
7. Clean up sessions
```

## Security Considerations

### API Key Management

1. **Store securely**: Use OpenWebUI's secret management
2. **Rotate regularly**: Update keys periodically
3. **Limit scope**: Use read-only keys where possible
4. **Audit usage**: Monitor API access logs

### Network Security

1. **Use HTTPS**: Always use encrypted connections
2. **IP Whitelisting**: Restrict server access if possible
3. **Rate Limiting**: Implement request limits
4. **CORS**: Configure appropriate CORS headers

### Session Isolation

1. **User Separation**: Use different API keys per user
2. **Resource Limits**: Set memory/CPU limits
3. **Timeout Policies**: Auto-cleanup idle sessions
4. **Access Control**: Implement session permissions

## Troubleshooting

### Common Issues

**"Tool not available"**
- Verify tool is enabled for the model
- Check tool import was successful
- Confirm API endpoint accessibility

**"Authentication failed"**
- Verify API key is correct
- Check Authorization header format
- Ensure key has necessary permissions

**"Session not found"**
- List active sessions first
- Check for session timeout
- Verify session name spelling

### Debug Mode

Enable debug logging in OpenWebUI:

1. Go to Settings → Advanced
2. Enable "Debug Mode"
3. Check browser console for API calls
4. Review request/response details

### Testing Integration

Test the integration manually:

```bash
# Test API access
curl -H "Authorization: Bearer your-api-key" https://your-server/

# Test from OpenWebUI server
docker exec openwebui curl https://your-server/
```

## Best Practices

### 1. Session Naming

Use consistent naming conventions:
- `project-component-purpose`
- `temp-*` for temporary sessions
- `test-*` for test sessions
- `prod-*` for production sessions

### 2. Error Handling

Always check for errors:
```
1. Send command to session
2. Get output
3. Check for error patterns
4. Handle failures gracefully
```

### 3. Resource Management

- Clean up sessions after use
- Set reasonable output limits
- Monitor active session count
- Implement session timeouts

### 4. Documentation

Document your setup:
- Available commands
- Session purposes
- Common workflows
- Troubleshooting steps

## Advanced Features

### Custom Actions

Create custom OpenWebUI actions:

```python
@action("setup_dev_environment")
def setup_dev_env(project_type: str):
    """Set up a complete development environment"""
    
    sessions = {
        "python": ["venv", "pip", "pytest"],
        "node": ["npm", "jest", "webpack"],
        "go": ["go mod", "go test"]
    }
    
    # Create appropriate sessions
    # Run setup commands
    # Return status
```

### Webhooks

Configure webhooks for events:

```json
{
  "webhooks": {
    "session_created": "https://your-webhook/created",
    "command_executed": "https://your-webhook/command",
    "session_deleted": "https://your-webhook/deleted"
  }
}
```

### Metrics and Monitoring

Track usage metrics:

- Session creation rate
- Command execution count
- Error frequency
- Resource utilization

## Examples Gallery

### DevOps Automation
```
Deploy my application to staging:
1. Run tests in test-session
2. Build Docker image in build-session
3. Push to registry
4. Deploy to Kubernetes in deploy-session
5. Run smoke tests
6. Show deployment status
```

### Code Review Assistant
```
Review this PR:
1. Create review-session
2. Clone the repository
3. Checkout the PR branch
4. Run linting tools
5. Run tests
6. Generate coverage report
7. Summarize findings
```

### Learning Assistant
```
Teach me FastAPI:
1. Create tutorial-session
2. Set up a new FastAPI project
3. Create a simple API endpoint
4. Run the server
5. Test with curl
6. Explain each step
```

## Resources

- [OpenWebUI Documentation](https://docs.openwebui.com)
- [OpenAPI Specification](https://www.openapis.org/)
- [FastAPI-Tmux API Reference](/docs/api-reference.md)
- [Security Best Practices](/docs/security.md)
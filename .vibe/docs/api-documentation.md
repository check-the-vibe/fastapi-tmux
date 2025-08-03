# Vibe Sessions API Documentation

## Overview

This document provides comprehensive documentation for the Vibe Sessions API, which allows programmatic control of Vibe coding sessions through a REST API and Model Context Protocol (MCP) endpoints.

## Base URL

```
http://localhost:8000
```

## Authentication

Most REST API endpoints require Bearer token authentication. Include your API key in the Authorization header:

```bash
Authorization: Bearer your-api-key
```

### Endpoints without Authentication

The following endpoints are publicly accessible:
- `GET /` - Container status
- `GET /openapi.json` - OpenAPI specification in JSON format
- `GET /openapi.yaml` - OpenAPI specification in YAML format
- `GET /mcp/` - MCP manifest
- `POST /mcp/execute` - MCP tool execution

## REST API Endpoints

### Status Endpoint

#### Get Container Status
```http
GET /
```

Returns the current status of the container including tmux version and session count.

**Response:**
```json
{
  "status": "running",
  "timestamp": "2025-08-03T12:00:00",
  "tmux_version": "3.2a",
  "sessions_count": 2
}
```

### Session Management

#### List All Sessions
```http
GET /session
Authorization: Bearer your-api-key
```

Returns a list of all active tmux sessions.

**Response:**
```json
{
  "sessions": [
    {
      "name": "my-session",
      "created": "2025-08-03T12:00:00",
      "windows": 2
    }
  ]
}
```

#### Create New Session
```http
POST /session
Authorization: Bearer your-api-key
Content-Type: application/json
```

**Request Body:**
```json
{
  "name": "my-session",    // Optional: auto-generated if not provided
  "command": "claude"      // Optional: defaults to "claude"
}
```

**Response (201 Created):**
```json
{
  "session": {
    "name": "my-session",
    "command": "claude",
    "status": "created"
  }
}
```

#### Get Session Output
```http
GET /session/{name}?lines=100
Authorization: Bearer your-api-key
```

Retrieves the last N lines from the session's terminal output.

**Parameters:**
- `name` (path): Session name
- `lines` (query): Number of lines to retrieve (default: 100)

**Response:**
```json
{
  "session_name": "my-session",
  "lines": 100,
  "output": "$ claude\nWelcome to Claude CLI\n..."
}
```

#### Send Keys to Session
```http
POST /session/{name}
Authorization: Bearer your-api-key
Content-Type: application/json
```

Send keyboard input to a tmux session.

**Request Body:**
```json
{
  "keys": "echo Hello World",
  "enter": true              // Optional: defaults to true
}
```

**Response:**
```json
{
  "session_name": "my-session",
  "keys_sent": "echo Hello World",
  "enter": true
}
```

#### Delete Session
```http
DELETE /session/{name}
Authorization: Bearer your-api-key
```

Terminates and removes a tmux session.

**Response:**
```json
{
  "session_name": "my-session",
  "status": "deleted"
}
```

## MCP (Model Context Protocol) Endpoints

### Get MCP Manifest
```http
GET /mcp/
```

Returns the MCP server manifest with available tools.

**Response:**
```json
{
  "name": "FastAPI Tmux MCP",
  "version": "1.0.0",
  "description": "Model Context Protocol server for tmux control",
  "tools": {
    "get_status": { ... },
    "list_sessions": { ... },
    "create_session": { ... },
    "get_session_output": { ... },
    "send_keys_to_session": { ... },
    "delete_session": { ... }
  }
}
```

### Execute MCP Tool
```http
POST /mcp/execute
Content-Type: application/json
```

Execute an MCP tool with given parameters.

**Request Body:**
```json
{
  "tool": "tool_name",
  "params": {
    // tool-specific parameters
  }
}
```

#### MCP Tool: get_status
```json
{
  "tool": "get_status",
  "params": {}
}
```

#### MCP Tool: list_sessions
```json
{
  "tool": "list_sessions",
  "params": {}
}
```

#### MCP Tool: create_session
```json
{
  "tool": "create_session",
  "params": {
    "name": "my-session",    // Optional
    "command": "bash"        // Optional
  }
}
```

#### MCP Tool: get_session_output
```json
{
  "tool": "get_session_output",
  "params": {
    "name": "my-session",    // Required
    "lines": 100             // Optional, default: 100
  }
}
```

#### MCP Tool: send_keys_to_session
```json
{
  "tool": "send_keys_to_session",
  "params": {
    "name": "my-session",    // Required
    "keys": "ls -la",        // Required
    "enter": true            // Optional, default: true
  }
}
```

#### MCP Tool: delete_session
```json
{
  "tool": "delete_session",
  "params": {
    "name": "my-session"     // Required
  }
}
```

## OpenAPI Documentation

### Access Methods

1. **Interactive Documentation:**
   - Swagger UI: `http://localhost:8000/docs` (requires authentication)
   - ReDoc: `http://localhost:8000/redoc` (requires authentication)

2. **Raw Specification:**
   - JSON: `http://localhost:8000/openapi.json` (no authentication)
   - YAML: `http://localhost:8000/openapi.yaml` (no authentication)

### Using the OpenAPI Spec

#### Download the specification:
```bash
# JSON format
curl http://localhost:8000/openapi.json > openapi.json

# YAML format
curl http://localhost:8000/openapi.yaml > openapi.yaml
```

#### Generate client libraries:
```bash
# TypeScript/JavaScript
npx openapi-generator-cli generate -i openapi.json -g typescript-axios -o ./client

# Python
openapi-generator generate -i openapi.json -g python -o ./client

# Go
openapi-generator generate -i openapi.json -g go -o ./client
```

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error description"
}
```

### Common Error Codes

- `400 Bad Request`: Invalid request parameters or body
- `401 Unauthorized`: Invalid or missing API key
- `404 Not Found`: Session or resource not found
- `500 Internal Server Error`: Server-side error

## CORS Configuration

The API supports CORS for cross-origin requests. Configure allowed origins via the `ALLOWED_ORIGINS` environment variable:

```bash
# Allow specific origins
ALLOWED_ORIGINS=https://app.example.com,https://api.example.com

# Allow all origins (development only)
ALLOWED_ORIGINS=*
```

## Rate Limiting

Currently, there are no rate limits implemented. Consider implementing rate limiting for production use.

## Webhooks

Webhooks are not currently supported but may be added in future versions for real-time session events.

## Examples

### Using cURL

```bash
# Create a session
curl -X POST http://localhost:8000/session \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "dev", "command": "bash"}'

# Send a command
curl -X POST http://localhost:8000/session/dev \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"keys": "ls -la", "enter": true}'

# Get output
curl http://localhost:8000/session/dev?lines=50 \
  -H "Authorization: Bearer your-api-key"
```

### Using Python

```python
import requests

API_KEY = "your-api-key"
BASE_URL = "http://localhost:8000"

headers = {"Authorization": f"Bearer {API_KEY}"}

# Create session
response = requests.post(
    f"{BASE_URL}/session",
    headers=headers,
    json={"name": "py-session", "command": "python3"}
)
session = response.json()

# Send command
requests.post(
    f"{BASE_URL}/session/py-session",
    headers=headers,
    json={"keys": "print('Hello from Python!')", "enter": True}
)

# Get output
output = requests.get(
    f"{BASE_URL}/session/py-session?lines=10",
    headers=headers
).json()
print(output["output"])
```

### Using JavaScript/TypeScript

```javascript
const API_KEY = 'your-api-key';
const BASE_URL = 'http://localhost:8000';

const headers = {
  'Authorization': `Bearer ${API_KEY}`,
  'Content-Type': 'application/json'
};

// Create session
const createSession = async () => {
  const response = await fetch(`${BASE_URL}/session`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      name: 'js-session',
      command: 'node'
    })
  });
  return response.json();
};

// Send command
const sendCommand = async (sessionName, command) => {
  const response = await fetch(`${BASE_URL}/session/${sessionName}`, {
    method: 'POST',
    headers,
    body: JSON.stringify({
      keys: command,
      enter: true
    })
  });
  return response.json();
};

// Get output
const getOutput = async (sessionName, lines = 100) => {
  const response = await fetch(
    `${BASE_URL}/session/${sessionName}?lines=${lines}`,
    { headers }
  );
  return response.json();
};
```

## Best Practices

1. **Session Naming**: Use descriptive session names to easily identify their purpose
2. **Resource Cleanup**: Always delete sessions when done to free resources
3. **Error Handling**: Implement proper error handling for all API calls
4. **Output Polling**: When waiting for command output, implement exponential backoff
5. **Security**: Never expose your API key in client-side code
6. **Session Limits**: Be mindful of creating too many sessions to avoid resource exhaustion

## Troubleshooting

### Common Issues

1. **Session Already Exists**: Ensure unique session names or delete existing sessions
2. **Session Not Found**: Verify the session exists using the list endpoint
3. **Authentication Failed**: Check that your API key is correct and properly formatted
4. **Empty Output**: Commands may take time to execute; wait and retry
5. **CORS Errors**: Ensure your origin is allowed in the CORS configuration

### Debug Tips

1. Use the `/` endpoint to verify the container is running
2. Check `/session` to see all active sessions
3. Use smaller line counts when retrieving output for better performance
4. Monitor container logs for detailed error information

## Version History

- **1.0.0**: Initial release with basic tmux control and MCP integration
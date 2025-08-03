# Vibe Sessions

A Docker image that runs Vibe coding sessions through FastAPI, allowing users to create and manage interactive coding sessions via REST API and MCP. By default, new sessions automatically run the Claude CLI for AI-powered coding.

## Features

- Create and manage Vibe coding sessions via REST API
- Send commands to Vibe sessions
- Retrieve output from Vibe sessions
- Automatic Claude CLI integration
- API key authentication for security
- Docker and docker-compose support
- Devcontainer configuration for VS Code
- Comprehensive OpenAPI/Swagger documentation
- CORS support for external service integration
- Fully typed API with Pydantic models
- MCP (Model Context Protocol) server for AI model integration

## Quick Start

### Using Docker Compose

1. Clone the repository:
```bash
git clone https://github.com/yourusername/fastapi-tmux.git
cd fastapi-tmux
```

2. Create a `.env` file from the example:
```bash
cp .env.example .env
# Edit .env and set your API_KEY
```

3. Build and run with docker-compose:
```bash
docker-compose up -d
```

### Using Docker

1. Build the image:
```bash
docker build -t fastapi-tmux .
```

2. Run the container:
```bash
docker run -d -p 8000:8000 -e API_KEY=your-secure-api-key fastapi-tmux
```

## API Endpoints

All endpoints require Bearer token authentication using the API_KEY.

### Status
- `GET /` - Get container status and Vibe session information

### Session Management
- `GET /session` - List all Vibe sessions
- `POST /session` - Create a new session
  ```json
  {
    "name": "my-session",  // optional
    "command": "claude"    // optional, defaults to "claude"
  }
  ```

### Session Interaction
- `GET /session/{name}` - Get last N lines from session (default: 100)
  - Query param: `?lines=50`
- `POST /session/{name}` - Send keys to session
  ```json
  {
    "keys": "ls -la",
    "enter": true  // optional, defaults to true
  }
  ```
- `DELETE /session/{name}` - Delete a Vibe session

## Authentication

Include the API key in the Authorization header:
```bash
curl -H "Authorization: Bearer your-api-key" http://localhost:8000/session
```

## Example Usage

### Create a new session
```bash
curl -X POST http://localhost:8000/session \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "dev-session", "command": "claude"}'
```

### Send a command to the session
```bash
curl -X POST http://localhost:8000/session/dev-session \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"keys": "echo Hello World", "enter": true}'
```

### Get session output
```bash
curl http://localhost:8000/session/dev-session?lines=50 \
  -H "Authorization: Bearer your-api-key"
```

### Delete a session
```bash
curl -X DELETE http://localhost:8000/session/dev-session \
  -H "Authorization: Bearer your-api-key"
```

## Development

### Using VS Code Devcontainer

1. Open the project in VS Code
2. Install the "Dev Containers" extension
3. Use the command palette: "Dev Containers: Reopen in Container"

### Running Locally

1. Install requirements:
```bash
pip install -r requirements.txt
```

2. Install tmux:
```bash
# Ubuntu/Debian
sudo apt-get install tmux

# macOS
brew install tmux
```

3. Run the application:
```bash
uvicorn app.main:app --reload
```

## Environment Variables

- `API_KEY` - API key for authentication (default: "default-api-key")

## Security Considerations

- Always use a strong API key in production
- Run the container with minimal privileges
- Consider using HTTPS in production environments
- Validate and sanitize all user inputs

## OpenAPI Documentation

### Interactive Documentation

Once the container is running, you can access:
- **Swagger UI**: http://localhost:8000/docs (requires authentication)
- **ReDoc**: http://localhost:8000/redoc (requires authentication)
- **OpenAPI JSON**: http://localhost:8000/openapi.json (no authentication required)
- **OpenAPI YAML**: http://localhost:8000/openapi.yaml (no authentication required)

### Exporting OpenAPI Specification

Export the OpenAPI spec for use with external tools:

```bash
# Download directly from running container
curl http://localhost:8000/openapi.json > openapi.json

# Or use the export script (requires container running)
python export_openapi.py --output api-spec.json --format json
python export_openapi.py --output api-spec.yaml --format yaml
```

### CORS Configuration

The API supports CORS for external service access. Configure allowed origins via environment variable:

```bash
# Allow specific origins (comma-separated)
ALLOWED_ORIGINS=https://app.example.com,https://api.example.com

# Allow all origins (development only)
ALLOWED_ORIGINS=*
```

## External Service Integration

The API is designed for easy integration with external services:

1. **Authentication**: Use Bearer token with your API key
2. **CORS**: Configured for cross-origin requests
3. **OpenAPI**: Import the spec into your API client or code generator
4. **Type Safety**: All endpoints have typed request/response models

Example using the OpenAPI spec with code generators:
```bash
# Generate TypeScript client
npx openapi-generator-cli generate -i openapi.json -g typescript-axios -o ./client

# Generate Python client
openapi-generator generate -i openapi.json -g python -o ./client
```

## MCP (Model Context Protocol) Integration

This API includes built-in MCP endpoints that expose Vibe session control functionality as tools for AI models. The MCP integration runs within the same FastAPI application and Docker container to enable AI-assisted coding sessions.

### MCP Endpoints

The MCP functionality is available at `/mcp/` with these endpoints:

- `GET /mcp/` - Returns the MCP manifest with available tools
- `POST /mcp/execute` - Executes MCP tools with given parameters

### Available MCP Tools

AI models can use these tools through the MCP protocol:

- **get_status**: Check container and Vibe server status
- **list_sessions**: Get all active Vibe sessions  
- **create_session**: Create a new Vibe session with optional command
- **get_session_output**: Retrieve terminal output from a session
- **send_keys_to_session**: Send keyboard input to a session
- **delete_session**: Terminate and remove a session

### Using MCP Tools

To execute an MCP tool, send a POST request to `/mcp/execute`:

```bash
# Get status
curl -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_status", "params": {}}'

# Create a session
curl -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "create_session",
    "params": {
      "name": "dev-session",
      "command": "bash"
    }
  }'

# Send keys to session
curl -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{
    "tool": "send_keys_to_session",
    "params": {
      "name": "dev-session",
      "keys": "ls -la",
      "enter": true
    }
  }'
```

### Architecture

The MCP integration is built directly into the FastAPI application:

```
AI Model <-> MCP Protocol <-> Vibe Sessions MCP <-> Session Manager <-> tmux
```

All functionality runs in a single Docker container with:
- FastAPI handling both REST and MCP endpoints
- Shared tmux manager instance
- Unified authentication (MCP endpoints are public, tmux operations handled internally)
- Single process, no external dependencies

### Benefits

- **Single Container**: Everything runs in one Docker container
- **Unified API**: REST and MCP endpoints share the same codebase
- **No Extra Dependencies**: MCP functionality uses the same session manager
- **Simplified Deployment**: One image, one process, one port

## Documentation

Additional documentation is available in the `.vibe/docs/` directory:

- [API Documentation](.vibe/docs/api-documentation.md) - Comprehensive API reference
- [MCP Integration Guide](.vibe/docs/mcp-integration-guide.md) - Guide for using MCP endpoints
- [Project Overview](.vibe/docs/project-overview.md) - Architecture and design details
- [Docker Research](.vibe/docs/docker-research.md) - Docker setup details
- [FastAPI Research](.vibe/docs/fastapi-research.md) - FastAPI patterns and best practices
- [Tmux Research](.vibe/docs/tmux-research.md) - Tmux automation details
- [Devcontainer Research](.vibe/docs/devcontainer-research.md) - Development container setup

## License

MIT
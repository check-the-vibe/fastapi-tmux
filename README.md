# FastAPI-Tmux

A powerful REST API and MCP (Model Context Protocol) server for managing tmux-based coding sessions. This project provides programmatic control over terminal sessions, enabling AI assistants and external tools to create, interact with, and manage isolated coding environments.

## 🚀 Features

- **RESTful API** for tmux session management
- **MCP Server** for AI model integration (Claude, VSCode, etc.)
- **GitHub Codespaces** optimized with automatic port forwarding
- **Docker-based** architecture for easy deployment
- **Interactive coding sessions** with Claude CLI integration
- **Real-time terminal output** retrieval
- **Secure API key authentication**
- **CORS support** for web integrations
- **OpenAPI/Swagger documentation**
- **SSE (Server-Sent Events)** for MCP compatibility

## 🎯 Use Cases

- **AI-Powered Development**: Let AI assistants control coding environments
- **Remote Development**: Access coding sessions from anywhere via API
- **CI/CD Integration**: Automate testing and deployment workflows
- **Educational Platforms**: Provide isolated coding environments for students
- **Code Execution Services**: Run code snippets in controlled environments

## 🏃 Quick Start

### GitHub Codespaces (Recommended)

1. **Open in Codespaces**:
   [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/yourusername/fastapi-tmux)

2. **Set Environment Variables**:
   - Go to Settings → Secrets → Codespaces
   - Add `ANTHROPIC_API_KEY` for Claude CLI
   - Add `API_KEY` for API authentication

3. **Access the API**:
   - The service starts automatically on port 8000
   - Codespaces provides a public URL: `https://<codespace-name>-8000.app.github.dev`
   - API docs: `https://<codespace-name>-8000.app.github.dev/docs`

### Docker Compose

```bash
# Clone the repository
git clone https://github.com/yourusername/fastapi-tmux.git
cd fastapi-tmux

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Start the service
docker-compose up -d

# Access at http://localhost:8000
```

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Install tmux
# Ubuntu/Debian: sudo apt-get install tmux
# macOS: brew install tmux

# Run the application
uvicorn app.main:app --reload
```

## 🔌 Integration Guides

### MCP Client Integration

FastAPI-Tmux includes an MCP server compatible with various AI clients:

#### Claude Desktop

Add to your Claude Desktop configuration:
```json
{
  "mcpServers": {
    "fastapi-tmux": {
      "url": "https://<your-codespace>-8000.app.github.dev/mcp/sse",
      "headers": {
        "Authorization": "Bearer your-api-key"
      }
    }
  }
}
```

#### Claude Code (CLI)

```bash
# In your project's .claude/mcp.json
{
  "servers": {
    "fastapi-tmux": {
      "url": "https://<your-codespace>-8000.app.github.dev/mcp/sse",
      "headers": {
        "Authorization": "Bearer your-api-key"
      }
    }
  }
}
```

#### VSCode Extension

Configure in your VSCode settings:
```json
{
  "mcp.servers": {
    "fastapi-tmux": {
      "endpoint": "https://<your-codespace>-8000.app.github.dev/mcp/sse",
      "apiKey": "your-api-key"
    }
  }
}
```

### OpenWebUI Integration

FastAPI-Tmux can be integrated with OpenWebUI as a tool:

1. Export the OpenAPI specification:
   ```bash
   curl https://<your-service>/openapi.json > fastapi-tmux.json
   ```

2. Import into OpenWebUI:
   - Navigate to Tools → Import
   - Upload `fastapi-tmux.json`
   - Configure authentication with your API key

3. Use in conversations to manage coding sessions

## 📡 API Overview

### Authentication

All REST endpoints require Bearer token authentication:
```bash
curl -H "Authorization: Bearer your-api-key" https://api.example.com/session
```

### Core Endpoints

#### Session Management
- `GET /` - Service status
- `GET /session` - List all sessions
- `POST /session` - Create new session
- `GET /session/{name}` - Get session output
- `POST /session/{name}` - Send keys to session
- `DELETE /session/{name}` - Delete session

#### MCP Endpoints
- `GET /mcp/sse` - SSE endpoint for MCP clients
- `POST /mcp/messages` - Message processing endpoint

### Example Usage

```bash
# Create a new coding session
curl -X POST https://api.example.com/session \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"name": "dev-session", "command": "claude"}'

# Send a command
curl -X POST https://api.example.com/session/dev-session \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"keys": "print(\"Hello, World!\")", "enter": true}'

# Get output
curl https://api.example.com/session/dev-session?lines=50 \
  -H "Authorization: Bearer your-api-key"
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `API_KEY` | API authentication key | `default-api-key` |
| `ANTHROPIC_API_KEY` | Claude API key for CLI | - |
| `ALLOWED_ORIGINS` | CORS allowed origins | `*` |
| `DEFAULT_API_KEY` | Default key for MCP | `default-mcp-key` |
| `CODESPACES` | Auto-detected in Codespaces | `false` |

### GitHub Codespaces Setup

The project automatically configures itself when running in Codespaces:
- Detects Codespace environment
- Configures proper base URLs
- Sets up port forwarding
- Displays connection information on startup

To make your Codespace publicly accessible:
1. Go to the Ports tab in VS Code
2. Right-click on port 8000
3. Select "Port Visibility" → "Public"

## 📚 Documentation

- [API Reference](./docs/api-reference.md) - Complete endpoint documentation
- [MCP Integration](./docs/mcp-integration.md) - MCP protocol details
- [Security Guide](./docs/security.md) - Authentication and security best practices
- [Deployment Guide](./docs/deployment.md) - Production deployment options

Additional research documents in `.vibe/docs/`:
- `codespaces-research.md` - GitHub Codespaces integration details
- `docker-research.md` - Container architecture
- `fastapi-research.md` - FastAPI patterns
- `tmux-research.md` - Tmux automation

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   MCP Clients   │     │  REST Clients   │     │    OpenWebUI    │
│ (Claude, VSCode)│     │  (curl, SDKs)   │     │   Integration   │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                         │
         └───────────────────────┴─────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │     FastAPI Server      │
                    │  ┌─────────────────┐    │
                    │  │   MCP SSE       │    │
                    │  │   Endpoints      │    │
                    │  └─────────────────┘    │
                    │  ┌─────────────────┐    │
                    │  │   REST API      │    │
                    │  │   Endpoints      │    │
                    │  └─────────────────┘    │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │     Tmux Manager        │
                    │  ┌─────────────────┐    │
                    │  │ Session Control │    │
                    │  └─────────────────┘    │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   Tmux Sessions         │
                    │  ┌─────┬─────┬─────┐    │
                    │  │ S1  │ S2  │ S3  │    │
                    │  └─────┴─────┴─────┘    │
                    └─────────────────────────┘
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- MCP protocol by [Anthropic](https://anthropic.com/)
- Terminal multiplexing by [tmux](https://github.com/tmux/tmux)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/fastapi-tmux/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/fastapi-tmux/discussions)
- **Email**: support@example.com

---

Made with ❤️ for developers who love automation
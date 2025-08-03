# MCP Integration Guide

## Overview

The Model Context Protocol (MCP) integration in Vibe Sessions allows AI models to control coding sessions through a standardized tool interface. This guide explains how to use the MCP endpoints and integrate them with AI applications for AI-powered coding sessions.

## What is MCP?

MCP (Model Context Protocol) is a protocol that enables AI models to interact with external tools and services in a standardized way. In Vibe Sessions, MCP provides a tool-based interface for AI models to:

- Create and manage Vibe coding sessions
- Execute commands in terminal sessions
- Retrieve output from running processes
- Control terminal environments programmatically

## Architecture

```
┌─────────────┐     MCP Protocol      ┌──────────────────┐
│  AI Model   │ ◄─────────────────► │ Vibe Sessions MCP│
│  (Claude,   │                      │    Endpoints     │
│   GPT, etc) │                      └────────┬─────────┘
└─────────────┘                               │
                                              │
                                    ┌─────────▼─────────┐
                                    │ Session Manager   │
                                    └─────────┬─────────┘
                                              │
                                    ┌─────────▼─────────┐
                                    │  Vibe sessions    │
                                    └───────────────────┘
```

## MCP Endpoints

### 1. Get MCP Manifest

```http
GET /mcp/
```

Returns the manifest describing all available tools.

**Example Response:**
```json
{
  "name": "Vibe Sessions MCP",
  "version": "1.0.0",
  "description": "Model Context Protocol server for Vibe coding sessions",
  "tools": {
    "get_status": {
      "description": "Get container status including tmux version and session count",
      "parameters": {}
    },
    "list_sessions": {
      "description": "List all active tmux sessions",
      "parameters": {}
    },
    "create_session": {
      "description": "Create a new tmux session",
      "parameters": {
        "name": {
          "type": "string",
          "description": "Session name (optional)",
          "required": false
        },
        "command": {
          "type": "string",
          "description": "Command to run (optional, defaults to 'claude')",
          "required": false
        }
      }
    },
    // ... other tools
  }
}
```

### 2. Execute MCP Tool

```http
POST /mcp/execute
Content-Type: application/json
```

Executes a specific tool with provided parameters.

**Request Format:**
```json
{
  "tool": "tool_name",
  "params": {
    // tool-specific parameters
  }
}
```

## Available Tools

### 1. get_status

Get the current status of the container and tmux server.

**Request:**
```json
{
  "tool": "get_status",
  "params": {}
}
```

**Response:**
```json
{
  "status": "running",
  "tmux_version": "3.2a",
  "sessions_count": 2
}
```

### 2. list_sessions

List all active tmux sessions with their details.

**Request:**
```json
{
  "tool": "list_sessions",
  "params": {}
}
```

**Response:**
```json
{
  "sessions": [
    {
      "name": "dev-session",
      "created": "2025-08-03T12:00:00",
      "windows": 1
    },
    {
      "name": "claude-session",
      "created": "2025-08-03T12:05:00",
      "windows": 2
    }
  ]
}
```

### 3. create_session

Create a new tmux session with an optional startup command.

**Request:**
```json
{
  "tool": "create_session",
  "params": {
    "name": "my-session",
    "command": "python3"
  }
}
```

**Response:**
```json
{
  "session": {
    "name": "my-session",
    "command": "python3",
    "status": "created"
  }
}
```

### 4. get_session_output

Retrieve the terminal output from a specific session.

**Request:**
```json
{
  "tool": "get_session_output",
  "params": {
    "name": "my-session",
    "lines": 50
  }
}
```

**Response:**
```json
{
  "session_name": "my-session",
  "lines": 50,
  "output": "Python 3.11.0\n>>> print('Hello')\nHello\n>>> "
}
```

### 5. send_keys_to_session

Send keyboard input to a tmux session.

**Request:**
```json
{
  "tool": "send_keys_to_session",
  "params": {
    "name": "my-session",
    "keys": "print('Hello from MCP!')",
    "enter": true
  }
}
```

**Response:**
```json
{
  "session_name": "my-session",
  "keys_sent": "print('Hello from MCP!')",
  "enter": true
}
```

### 6. delete_session

Terminate and remove a tmux session.

**Request:**
```json
{
  "tool": "delete_session",
  "params": {
    "name": "my-session"
  }
}
```

**Response:**
```json
{
  "session_name": "my-session",
  "status": "deleted"
}
```

## Integration Examples

### Python Integration

```python
import requests
import json

class MCPClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.mcp_url = f"{base_url}/mcp"
    
    def get_manifest(self):
        """Get the MCP manifest"""
        response = requests.get(f"{self.mcp_url}/")
        return response.json()
    
    def execute_tool(self, tool_name, params=None):
        """Execute an MCP tool"""
        payload = {
            "tool": tool_name,
            "params": params or {}
        }
        response = requests.post(
            f"{self.mcp_url}/execute",
            json=payload
        )
        return response.json()
    
    def create_session(self, name=None, command="bash"):
        """Create a new tmux session"""
        return self.execute_tool("create_session", {
            "name": name,
            "command": command
        })
    
    def send_command(self, session_name, command):
        """Send a command to a session"""
        return self.execute_tool("send_keys_to_session", {
            "name": session_name,
            "keys": command,
            "enter": True
        })
    
    def get_output(self, session_name, lines=100):
        """Get output from a session"""
        return self.execute_tool("get_session_output", {
            "name": session_name,
            "lines": lines
        })

# Example usage
client = MCPClient()

# Create a Python session
session = client.create_session("py-demo", "python3")
print(f"Created session: {session}")

# Send a command
client.send_command("py-demo", "import sys; print(sys.version)")

# Get output
output = client.get_output("py-demo", lines=10)
print(f"Output: {output['output']}")

# Clean up
client.execute_tool("delete_session", {"name": "py-demo"})
```

### JavaScript/TypeScript Integration

```typescript
interface MCPTool {
  tool: string;
  params: Record<string, any>;
}

interface MCPResponse {
  [key: string]: any;
}

class MCPClient {
  private baseUrl: string;
  private mcpUrl: string;

  constructor(baseUrl: string = "http://localhost:8000") {
    this.baseUrl = baseUrl;
    this.mcpUrl = `${baseUrl}/mcp`;
  }

  async getManifest(): Promise<any> {
    const response = await fetch(`${this.mcpUrl}/`);
    return response.json();
  }

  async executeTool(toolName: string, params: any = {}): Promise<MCPResponse> {
    const response = await fetch(`${this.mcpUrl}/execute`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        tool: toolName,
        params: params
      })
    });
    return response.json();
  }

  async createSession(name?: string, command: string = "bash"): Promise<MCPResponse> {
    return this.executeTool("create_session", { name, command });
  }

  async sendCommand(sessionName: string, command: string): Promise<MCPResponse> {
    return this.executeTool("send_keys_to_session", {
      name: sessionName,
      keys: command,
      enter: true
    });
  }

  async getOutput(sessionName: string, lines: number = 100): Promise<MCPResponse> {
    return this.executeTool("get_session_output", {
      name: sessionName,
      lines: lines
    });
  }
}

// Example usage
async function demo() {
  const client = new MCPClient();
  
  // Create a Node.js session
  const session = await client.createSession("node-demo", "node");
  console.log("Created session:", session);
  
  // Send JavaScript code
  await client.sendCommand("node-demo", "console.log('Hello from MCP!')");
  
  // Get output
  const output = await client.getOutput("node-demo", 10);
  console.log("Output:", output.output);
  
  // Clean up
  await client.executeTool("delete_session", { name: "node-demo" });
}
```

## AI Model Integration

### For Claude or GPT Integration

When integrating with AI models, you can describe the available tools using the MCP manifest:

```python
# Example prompt for AI model
prompt = """
You have access to a tmux control system through MCP tools. Available tools:

1. get_status - Check system status
2. list_sessions - List all tmux sessions
3. create_session(name, command) - Create a new session
4. get_session_output(name, lines) - Get terminal output
5. send_keys_to_session(name, keys, enter) - Send commands
6. delete_session(name) - Delete a session

You can use these tools to help users with terminal operations.
"""

# The AI model can then generate tool calls like:
tool_calls = [
    {
        "tool": "create_session",
        "params": {"name": "demo", "command": "bash"}
    },
    {
        "tool": "send_keys_to_session",
        "params": {"name": "demo", "keys": "ls -la", "enter": true}
    }
]
```

## Use Cases

### 1. Code Execution Environment

AI models can create isolated environments for running code:

```python
# Create a Python environment
create_session("python-env", "python3")

# Run Python code
send_keys_to_session("python-env", "def factorial(n):")
send_keys_to_session("python-env", "    return 1 if n <= 1 else n * factorial(n-1)")
send_keys_to_session("python-env", "")
send_keys_to_session("python-env", "print(factorial(5))")

# Get results
output = get_session_output("python-env", 20)
```

### 2. System Administration

AI models can help with system tasks:

```python
# Create admin session
create_session("admin", "bash")

# Check system status
send_keys_to_session("admin", "df -h")
send_keys_to_session("admin", "free -m")
send_keys_to_session("admin", "ps aux | head -10")

# Get system info
output = get_session_output("admin", 50)
```

### 3. Development Workflow

AI models can assist with development tasks:

```python
# Create development session
create_session("dev", "bash")

# Set up project
send_keys_to_session("dev", "git clone https://github.com/user/repo.git")
send_keys_to_session("dev", "cd repo")
send_keys_to_session("dev", "npm install")
send_keys_to_session("dev", "npm test")

# Monitor progress
output = get_session_output("dev", 100)
```

## Best Practices

### 1. Session Management

- Always clean up sessions when done
- Use descriptive session names
- Implement timeouts for long-running operations
- Monitor resource usage

### 2. Error Handling

```python
try:
    result = client.execute_tool("create_session", {"name": "test"})
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")

# Check for application-level errors
if "error" in result:
    print(f"Tool error: {result['error']}")
```

### 3. Output Processing

```python
def wait_for_output(client, session_name, expected_text, timeout=30):
    """Wait for specific output in a session"""
    import time
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        output = client.get_output(session_name, lines=50)
        if expected_text in output.get("output", ""):
            return True
        time.sleep(1)
    
    return False

# Wait for command completion
if wait_for_output(client, "build-session", "Build complete"):
    print("Build finished successfully")
```

### 4. Concurrent Operations

```python
import asyncio
import aiohttp

async def async_execute_tool(session, tool_name, params):
    """Async tool execution"""
    async with session.post(
        "http://localhost:8000/mcp/execute",
        json={"tool": tool_name, "params": params}
    ) as response:
        return await response.json()

async def run_parallel_commands():
    """Run commands in multiple sessions concurrently"""
    async with aiohttp.ClientSession() as session:
        tasks = [
            async_execute_tool(session, "create_session", {"name": f"worker-{i}"})
            for i in range(5)
        ]
        results = await asyncio.gather(*tasks)
        return results
```

## Security Considerations

1. **Input Validation**: Always validate and sanitize commands before sending
2. **Session Isolation**: Each session runs in its own tmux environment
3. **Resource Limits**: Implement limits on session count and output size
4. **Command Filtering**: Consider filtering dangerous commands
5. **Audit Logging**: Log all MCP tool executions for security monitoring

## Troubleshooting

### Common Issues

1. **Tool Not Found**
   - Verify tool name matches exactly
   - Check the manifest for available tools

2. **Parameter Errors**
   - Ensure required parameters are provided
   - Check parameter types match expected format

3. **Session Conflicts**
   - Use unique session names
   - Delete existing sessions before creating new ones

4. **Output Truncation**
   - Increase the `lines` parameter
   - Implement pagination for large outputs

### Debug Logging

Enable debug logging to troubleshoot issues:

```python
import logging

logging.basicConfig(level=logging.DEBUG)

# Log all MCP requests
def debug_execute_tool(client, tool_name, params):
    logging.debug(f"Executing tool: {tool_name}")
    logging.debug(f"Parameters: {params}")
    
    result = client.execute_tool(tool_name, params)
    
    logging.debug(f"Result: {result}")
    return result
```

## Future Enhancements

Potential future MCP features:

1. **Window and Pane Management**: Control tmux windows and panes
2. **File Operations**: Read/write files in sessions
3. **Process Monitoring**: Get detailed process information
4. **Session Persistence**: Save and restore session states
5. **Event Streaming**: Real-time output streaming via WebSockets
6. **Batch Operations**: Execute multiple tools in one request

## Conclusion

The MCP integration in FastAPI-Tmux provides a powerful interface for AI models to interact with terminal environments. By following the patterns and best practices in this guide, you can build robust integrations that enable AI-assisted terminal automation and management.
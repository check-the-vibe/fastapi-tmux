#!/bin/bash
# Test MCP integration

echo "Testing MCP Integration..."
echo

# 1. Get MCP manifest
echo "1. Getting MCP manifest..."
curl -s http://localhost:8000/mcp/ | jq '.name, .version'
echo

# 2. Get status via MCP
echo "2. Getting status via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_status", "params": {}}' | jq
echo

# 3. Create a session via MCP
echo "3. Creating session via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "create_session", "params": {"name": "mcp-test", "command": "bash"}}' | jq
echo

# 4. Send keys via MCP
echo "4. Sending keys via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "send_keys_to_session", "params": {"name": "mcp-test", "keys": "echo MCP integration working!", "enter": true}}' | jq
echo

# Wait a moment for command to execute
sleep 1

# 5. Get output via MCP
echo "5. Getting output via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_session_output", "params": {"name": "mcp-test", "lines": 10}}' | jq
echo

# 6. List sessions via MCP
echo "6. Listing sessions via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "list_sessions", "params": {}}' | jq
echo

# 7. Delete session via MCP
echo "7. Deleting session via MCP..."
curl -s -X POST http://localhost:8000/mcp/execute \
  -H "Content-Type: application/json" \
  -d '{"tool": "delete_session", "params": {"name": "mcp-test"}}' | jq
echo

echo "MCP integration test complete!"
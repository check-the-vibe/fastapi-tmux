#!/bin/bash
set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_info() {
    echo -e "${BLUE}[i]${NC} $1"
}

# Print banner
echo -e "${BLUE}"
echo "═══════════════════════════════════════════════════════════════"
echo "                    FastAPI-Tmux Server                        "
echo "═══════════════════════════════════════════════════════════════"
echo -e "${NC}"

# Start tmux server
tmux start-server
print_status "Tmux server started"

# GitHub Codespaces specific configuration
if [ "$CODESPACES" = "true" ]; then
    echo ""
    print_info "Running in GitHub Codespaces"
    
    # Get the Codespace URL
    CODESPACE_URL="https://${CODESPACE_NAME}-8000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
    
    echo ""
    echo -e "${BLUE}════════════════════ Connection Info ═══════════════════════${NC}"
    echo -e "API URL:        ${GREEN}${CODESPACE_URL}${NC}"
    echo -e "API Docs:       ${GREEN}${CODESPACE_URL}/docs${NC}"
    echo -e "OpenAPI JSON:   ${GREEN}${CODESPACE_URL}/openapi.json${NC}"
    echo -e "MCP SSE URL:    ${GREEN}${CODESPACE_URL}/mcp/sse${NC}"
    echo ""
    echo -e "${YELLOW}Note: Make port 8000 public for external access:${NC}"
    echo -e "  1. Go to the Ports tab in VS Code"
    echo -e "  2. Right-click on port 8000"
    echo -e "  3. Select 'Port Visibility' → 'Public'"
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo ""
    
    # Create a welcome file with connection info
    cat > /tmp/fastapi-tmux-welcome.txt << EOF
FastAPI-Tmux Server Running in GitHub Codespaces

Connection Information:
- API URL: ${CODESPACE_URL}
- API Docs: ${CODESPACE_URL}/docs
- OpenAPI JSON: ${CODESPACE_URL}/openapi.json
- MCP SSE URL: ${CODESPACE_URL}/mcp/sse

Quick Test Commands:
# Check status
curl -H "Authorization: Bearer ${API_KEY:-default-api-key}" ${CODESPACE_URL}/

# Create a session
curl -X POST ${CODESPACE_URL}/session \\
  -H "Authorization: Bearer ${API_KEY:-default-api-key}" \\
  -H "Content-Type: application/json" \\
  -d '{"name": "test-session", "command": "claude"}'

MCP Client Configuration:
{
  "servers": {
    "fastapi-tmux": {
      "url": "${CODESPACE_URL}/mcp/sse",
      "headers": {
        "Authorization": "Bearer ${DEFAULT_API_KEY:-default-mcp-key}"
      }
    }
  }
}
EOF
    
    print_status "Connection info saved to /tmp/fastapi-tmux-welcome.txt"
    
    # Start FastAPI with proxy headers for Codespaces
    print_info "Starting FastAPI with proxy headers enabled..."
    exec uvicorn app.main:app \
        --host 0.0.0.0 \
        --port 8000 \
        --proxy-headers \
        --forwarded-allow-ips='*' \
        --log-level info
else
    # Local development
    print_info "Running in local environment"
    echo ""
    echo -e "${BLUE}════════════════════ Connection Info ═══════════════════════${NC}"
    echo -e "API URL:        ${GREEN}http://localhost:8000${NC}"
    echo -e "API Docs:       ${GREEN}http://localhost:8000/docs${NC}"
    echo -e "OpenAPI JSON:   ${GREEN}http://localhost:8000/openapi.json${NC}"
    echo -e "MCP SSE URL:    ${GREEN}http://localhost:8000/mcp/sse${NC}"
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo ""
    
    # Start FastAPI normally
    print_info "Starting FastAPI..."
    exec uvicorn app.main:app \
        --host 0.0.0.0 \
        --port 8000 \
        --log-level info
fi
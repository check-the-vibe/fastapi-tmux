#!/bin/bash

# Interactive Claude setup through tmux API
API_KEY="${API_KEY:-test-api-key-12345}"
BASE_URL="http://localhost:8000"
SESSION_NAME="claude-interactive"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Claude Setup CLI${NC}"
echo "================"
echo "API: $BASE_URL"
echo "Session: $SESSION_NAME"
echo

# Function to create session
create_session() {
    echo "Creating Claude session..."
    response=$(curl -s -X POST $BASE_URL/session \
        -H "Authorization: Bearer $API_KEY" \
        -H "Content-Type: application/json" \
        -d "{\"name\": \"$SESSION_NAME\", \"command\": \"claude\"}")
    
    if echo "$response" | grep -q "created"; then
        echo -e "${GREEN}✓ Session '$SESSION_NAME' created successfully${NC}"
        sleep 2
        return 0
    else
        echo -e "${RED}✗ Failed to create session${NC}"
        echo "$response"
        return 1
    fi
}

# Function to read output
read_output() {
    local lines=${1:-50}
    echo
    echo "============================================================"
    echo "Session Output (last $lines lines):"
    echo "============================================================"
    curl -s -H "Authorization: Bearer $API_KEY" \
        "$BASE_URL/session/$SESSION_NAME?lines=$lines" | \
        jq -r '.output[]' 2>/dev/null || echo "Failed to read output"
    echo "============================================================"
    echo
}

# Function to send keys
send_keys() {
    local keys="$1"
    local enter="${2:-true}"
    
    response=$(curl -s -X POST "$BASE_URL/session/$SESSION_NAME" \
        -H "Authorization: Bearer $API_KEY" \
        -H "Content-Type: application/json" \
        -d "{\"keys\": \"$keys\", \"enter\": $enter}")
    
    if echo "$response" | grep -q "keys_sent"; then
        echo -e "${GREEN}✓ Sent: '$keys'${NC}"
        sleep 1
    else
        echo -e "${RED}✗ Failed to send keys${NC}"
    fi
}

# Check if session exists
check_session() {
    curl -s -H "Authorization: Bearer $API_KEY" "$BASE_URL/session" | \
        jq -r '.sessions[].name' | grep -q "^$SESSION_NAME$"
}

# Function to delete session
delete_session() {
    echo "Deleting session '$SESSION_NAME'..."
    response=$(curl -s -X DELETE "$BASE_URL/session/$SESSION_NAME" \
        -H "Authorization: Bearer $API_KEY")
    
    if echo "$response" | grep -q "deleted"; then
        echo -e "${GREEN}✓ Session '$SESSION_NAME' deleted successfully${NC}"
        return 0
    else
        echo -e "${RED}✗ Failed to delete session${NC}"
        echo "$response"
        return 1
    fi
}

# Main logic
if ! check_session; then
    create_session || exit 1
else
    echo -e "${GREEN}✓ Using existing session '$SESSION_NAME'${NC}"
fi

# Show initial output
read_output 40

# Main loop
while true; do
    echo
    echo "Commands:"
    echo "  (r) Read current output"
    echo "  (s) Send keys"
    echo "  (n) Send keys without Enter"
    echo "  (d) Delete session and exit"
    echo "  (x) Exit (keep session)"
    echo
    read -p "Choice [r/s/n/d/x]: " choice
    
    case $choice in
        x|X)
            echo "Exiting (session kept)..."
            break
            ;;
        d|D)
            delete_session && echo "Session deleted. Exiting..."
            break
            ;;
        r|R)
            read -p "Number of lines to read [50]: " lines
            lines=${lines:-50}
            read_output $lines
            ;;
        s|S)
            read -p "Enter keys to send: " keys
            if [ -n "$keys" ]; then
                send_keys "$keys" true
                read_output 30
            fi
            ;;
        n|N)
            read -p "Enter keys to send (no Enter): " keys
            if [ -n "$keys" ]; then
                send_keys "$keys" false
                read_output 30
            fi
            ;;
        *)
            echo "Invalid choice"
            ;;
    esac
done
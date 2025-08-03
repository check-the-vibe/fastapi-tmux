# tmux Research Documentation

## Overview
This document contains research findings on tmux for building a REST API that controls tmux sessions within a Docker container.

## Key Concepts

### 1. Control Mode
tmux provides a Control Mode (`-C` flag) which is the primary mechanism for programmatic interaction:
- Text-based protocol for external applications
- Commands return output wrapped in `%begin` and `%end` blocks
- Supports asynchronous notifications
- Enables flow control and format subscriptions

Example:
```bash
tmux -C new    # Start control mode
lsp -a         # List panes
```

### 2. Server/Client Architecture
- tmux operates with a server/client model
- Supports multiple isolated servers using `-L` (socket name) and `-S` (socket path)
- Sessions can be detached and reattached
- Uses unique identifiers: panes (`%`), windows (`@`), sessions (`$`)

### 3. Essential Commands

#### Session Management
```bash
# Create session
tmux new-session -d -s <session_name>

# List sessions
tmux list-sessions

# Attach to session
tmux attach-session -t <session_name>

# Kill session
tmux kill-session -t <session_name>
```

#### Window Management
```bash
# Create new window
tmux new-window -t <session_name> -n <window_name>

# List windows
tmux list-windows -t <session_name>

# Select window
tmux select-window -t <session_name>:<window_index>

# Rename window
tmux rename-window -t <session_name>:<window_index> <new_name>
```

#### Pane Management
```bash
# Split window horizontally
tmux split-window -h -t <session_name>:<window_index>

# Split window vertically
tmux split-window -v -t <session_name>:<window_index>

# Send commands to pane
tmux send-keys -t <session_name>:<window_index>.<pane_index> "command" Enter

# Capture pane content
tmux capture-pane -t <session_name>:<window_index>.<pane_index> -p
```

## Best Practices for Automation

### Targeting and Identification
- Use unique identifiers for precise targeting
- Leverage session names, window names, and pane indices
- Implement error handling for server state changes

### Configuration Management
- Disable automatic window renaming for performance: `setw -g automatic-rename off`
- Configure escape-time based on network conditions
- Use version-aware configuration

### Scripting Pattern Example
```bash
# Create session with specific layout
tmux new-session -d -s api-session -n main
tmux split-window -h -t api-session:main
tmux send-keys -t api-session:main.0 "top" Enter
tmux send-keys -t api-session:main.1 "tail -f /var/log/app.log" Enter
```

## Security Considerations

### Container Security
- Run containers as non-root users
- Use specific image versions
- Drop unnecessary Linux capabilities
- Avoid privileged mode unless required
- Implement regular security updates

### tmux-Specific Security
- Be cautious with terminal escape sequences
- Manage SSH agent environment variables carefully
- Use isolated tmux servers with separate socket files
- Implement proper authentication/authorization for API access

### Environment Isolation
- Create separate tmux servers for different security contexts
- Use socket path isolation: `tmux -S /tmp/tmux-api new-session`
- Manage environment variables carefully

## API Implementation Recommendations

### Design Patterns
- Use tmux Control Mode for real-time session management
- Implement session lifecycle management
- Provide endpoints for session, window, and pane operations
- Support both synchronous and asynchronous operations

### Error Handling
- Handle tmux server unavailability gracefully
- Implement retry logic for transient failures
- Validate session/window/pane existence before operations
- Provide meaningful error messages

### Performance Considerations
- Cache session state to reduce command overhead
- Use bulk operations where possible
- Implement connection pooling for control mode sessions
- Monitor and limit concurrent tmux operations
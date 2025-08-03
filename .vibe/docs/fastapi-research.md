# FastAPI Research Documentation

## Overview
This document contains research findings on FastAPI for building a REST API that manages tmux sessions and executes shell commands within a Docker container.

## 1. Subprocess Management and Background Tasks

### Background Tasks
FastAPI provides built-in `BackgroundTasks` for lightweight operations after response:

```python
from fastapi import BackgroundTasks

def run_command(command: str):
    # Execute shell command logic here
    pass

@app.post("/execute/{command}")
async def execute_command(command: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(run_command, command)
    return {"message": "Command queued for execution"}
```

**Key Points:**
- Best for lightweight background processing
- Can access application variables and context
- For heavy computational tasks, consider Celery
- Supports both async and synchronous functions

### Async Subprocess Execution
```python
import asyncio

@app.post("/async-command/")
async def execute_async_command(command: str):
    process = await asyncio.create_subprocess_shell(
        command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    return {
        "command": command,
        "stdout": stdout.decode(),
        "stderr": stderr.decode(),
        "return_code": process.returncode
    }
```

## 2. WebSocket Support for Real-Time Communication

```python
from fastapi import WebSocket, WebSocketDisconnect

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Session {session_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

**Features:**
- Built-in WebSocket decorator
- Connection management for multiple clients
- Support for dependencies, cookies, and query parameters
- Proper error handling with `WebSocketDisconnect`

## 3. Error Handling and Exception Management

```python
from fastapi import HTTPException

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"message": f"ValueError: {str(exc)}"}
    )

@app.post("/tmux-session/")
async def create_tmux_session(session_name: str):
    if not session_name:
        raise HTTPException(
            status_code=400, 
            detail="Session name is required"
        )
    return {"session": session_name}
```

## 4. API Security and Authentication

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not verify_jwt_token(credentials.credentials):
        raise HTTPException(status_code=401, detail="Invalid token")
    return credentials.credentials

@app.post("/protected-command/")
async def protected_command(
    command: str, 
    token: str = Depends(verify_token)
):
    return {"message": "Command executed securely"}
```

**Supported Methods:**
- OAuth2 with various flows
- JWT token authentication
- API key authentication
- HTTP Basic authentication
- Role-based access control through dependencies

## 5. Request/Response Models with Pydantic

```python
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class TmuxSessionRequest(BaseModel):
    name: str
    commands: List[str] = []
    working_directory: Optional[str] = None

class TmuxSessionResponse(BaseModel):
    session_id: str
    name: str
    status: str
    created_at: datetime

@app.post("/tmux/create", response_model=TmuxSessionResponse)
async def create_session(session: TmuxSessionRequest):
    return TmuxSessionResponse(
        session_id="123",
        name=session.name,
        status="active",
        created_at=datetime.now()
    )
```

## 6. Dependency Injection for Managing Resources

```python
from typing import Annotated

class TmuxManager:
    def __init__(self):
        self.sessions = {}
    
    def create_session(self, name: str):
        # Tmux session creation logic
        pass
    
    def get_session(self, session_id: str):
        return self.sessions.get(session_id)

# Global instance
tmux_manager = TmuxManager()

async def get_tmux_manager() -> TmuxManager:
    return tmux_manager

@app.post("/sessions/")
async def create_session(
    name: str,
    manager: Annotated[TmuxManager, Depends(get_tmux_manager)]
):
    session = manager.create_session(name)
    return {"session": session}
```

## Best Practices for tmux Session Management

1. **Async/Await Patterns**: Use `async def` for I/O-bound operations like shell commands
2. **Session Lifecycle**: Use dependencies to manage tmux session creation, monitoring, and cleanup
3. **Real-time Updates**: Leverage WebSockets to stream command output and session status
4. **Error Recovery**: Implement robust error handling for tmux command failures
5. **Security**: Use authentication dependencies to protect sensitive shell operations
6. **Background Processing**: Use FastAPI's background tasks for long-running tmux operations
7. **Resource Cleanup**: Implement proper session cleanup using dependency lifecycle management

## Performance Considerations

- Use connection pooling for tmux control mode sessions
- Cache session state to reduce command overhead
- Implement rate limiting for API endpoints
- Monitor concurrent tmux operations
- Use async operations for all I/O-bound tasks
from fastapi import FastAPI, HTTPException, Depends, Body, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from typing import Optional, List
import os
from datetime import datetime

from .tmux_manager import TmuxManager
from .models import (
    SessionCreate, SessionResponse, SessionListResponse, SessionInfo,
    SendKeysRequest, SendKeysResponse, SessionOutputResponse,
    SessionDeleteResponse, StatusResponse, ErrorResponse
)
from .mcp_endpoints import mcp_router

# Initialize FastAPI with metadata
app = FastAPI(
    title="FastAPI Tmux API",
    summary="REST API for managing tmux sessions",
    description="""
## Overview

This API provides a REST interface for managing tmux sessions within a Docker container.
It allows external services to create and control tmux sessions, send commands, and retrieve output.

## Features

* **Session Management**: Create, list, and delete tmux sessions
* **Command Execution**: Send keys and commands to tmux sessions
* **Output Retrieval**: Get terminal output from sessions
* **Claude Integration**: Default sessions run Claude CLI
* **API Key Authentication**: Secure Bearer token authentication

## Authentication

All endpoints require Bearer token authentication. Include your API key in the Authorization header:

```
Authorization: Bearer your-api-key
```
""",
    version="1.0.0",
    terms_of_service="https://github.com/yourusername/fastapi-tmux/blob/main/LICENSE",
    contact={
        "name": "API Support",
        "url": "https://github.com/yourusername/fastapi-tmux",
        "email": "support@example.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Configure CORS
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "*")
if allowed_origins_env == "*":
    allowed_origins = ["*"]
else:
    allowed_origins = [origin.strip() for origin in allowed_origins_env.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
    expose_headers=["X-Total-Count"],
)

# Security
security = HTTPBearer(
    scheme_name="API Key",
    description="Bearer token authentication using API key"
)
tmux_manager = TmuxManager()

API_KEY = os.getenv("API_KEY", "default-api-key")


# Custom OpenAPI schema
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        terms_of_service=app.terms_of_service,
        contact=app.contact,
        license_info=app.license_info,
    )
    
    # Add security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "API Key",
            "description": "Enter your API key"
        }
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Override the openapi method
app.openapi = lambda: custom_openapi(app)


def verify_api_key(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if credentials.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return credentials.credentials


@app.get(
    "/",
    response_model=StatusResponse,
    summary="Get container status",
    description="Returns the current status of the container including tmux version and session count",
    tags=["Status"],
    responses={
        200: {
            "description": "Container status",
            "model": StatusResponse
        }
    }
)
async def get_status():
    """Get the current status of the container.
    
    This endpoint provides health check information and current state of the tmux server.
    """
    return StatusResponse(
        status="running",
        timestamp=datetime.now().isoformat(),
        tmux_version=tmux_manager.get_tmux_version(),
        sessions_count=len(tmux_manager.list_sessions())
    )


@app.get(
    "/session",
    response_model=SessionListResponse,
    summary="List all sessions",
    description="Returns a list of all active tmux sessions",
    tags=["Sessions"],
    dependencies=[Depends(verify_api_key)],
    responses={
        200: {
            "description": "List of sessions",
            "model": SessionListResponse
        },
        401: {
            "description": "Unauthorized - Invalid API key",
            "model": ErrorResponse
        }
    }
)
async def list_sessions(token: str = Depends(verify_api_key)):
    """Get all active tmux sessions.
    
    Returns a list of all tmux sessions with their creation time and window count.
    """
    sessions = tmux_manager.list_sessions()
    session_infos = [SessionInfo(**session) for session in sessions]
    return SessionListResponse(sessions=session_infos)


@app.post(
    "/session",
    response_model=dict,
    summary="Create a new session",
    description="Creates a new tmux session with optional name and startup command",
    tags=["Sessions"],
    dependencies=[Depends(verify_api_key)],
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Session created successfully",
            "content": {
                "application/json": {
                    "example": {
                        "session": {
                            "name": "my-session",
                            "command": "claude",
                            "status": "created"
                        }
                    }
                }
            }
        },
        400: {
            "description": "Bad request - Session already exists",
            "model": ErrorResponse
        },
        401: {
            "description": "Unauthorized - Invalid API key",
            "model": ErrorResponse
        }
    }
)
async def create_session(
    session: SessionCreate,
    token: str = Depends(verify_api_key)
):
    """Create a new tmux session.
    
    - **name**: Optional session name. If not provided, a unique name will be generated.
    - **command**: Command to run when session starts. Defaults to 'claude'.
    
    The session will be created in detached mode and the specified command will be executed.
    """
    try:
        session_info = tmux_manager.create_session(
            name=session.name,
            command=session.command
        )
        return {"session": session_info}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get(
    "/session/{name}",
    response_model=SessionOutputResponse,
    summary="Get session output",
    description="Returns the last N lines from the session's terminal output",
    tags=["Sessions"],
    dependencies=[Depends(verify_api_key)],
    responses={
        200: {
            "description": "Session output retrieved",
            "model": SessionOutputResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        },
        401: {
            "description": "Unauthorized - Invalid API key",
            "model": ErrorResponse
        }
    }
)
async def get_session_output(
    name: str,
    lines: int = 100,
    token: str = Depends(verify_api_key)
):
    """Get terminal output from a tmux session.
    
    - **name**: The name of the tmux session
    - **lines**: Number of lines to retrieve (default: 100)
    
    Returns the most recent terminal output from the specified session.
    """
    try:
        output = tmux_manager.get_session_output(name, lines)
        return SessionOutputResponse(
            session_name=name,
            lines=lines,
            output=output
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/session/{name}",
    response_model=SendKeysResponse,
    summary="Send keys to session",
    description="Send keyboard input to a tmux session",
    tags=["Sessions"],
    dependencies=[Depends(verify_api_key)],
    responses={
        200: {
            "description": "Keys sent successfully",
            "model": SendKeysResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        },
        401: {
            "description": "Unauthorized - Invalid API key",
            "model": ErrorResponse
        }
    }
)
async def send_keys_to_session(
    name: str,
    request: SendKeysRequest,
    token: str = Depends(verify_api_key)
):
    """Send keyboard input to a tmux session.
    
    - **name**: The name of the tmux session
    - **keys**: The keys/text to send to the session
    - **enter**: Whether to send Enter key after the text (default: true)
    
    This endpoint simulates keyboard input in the specified tmux session.
    """
    try:
        tmux_manager.send_keys(
            session_name=name,
            keys=request.keys,
            enter=request.enter
        )
        return SendKeysResponse(
            session_name=name,
            keys_sent=request.keys,
            enter=request.enter
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete(
    "/session/{name}",
    response_model=SessionDeleteResponse,
    summary="Delete a session",
    description="Terminates and removes a tmux session",
    tags=["Sessions"],
    dependencies=[Depends(verify_api_key)],
    responses={
        200: {
            "description": "Session deleted successfully",
            "model": SessionDeleteResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        },
        401: {
            "description": "Unauthorized - Invalid API key",
            "model": ErrorResponse
        }
    }
)
async def delete_session(
    name: str,
    token: str = Depends(verify_api_key)
):
    """Delete a tmux session.
    
    - **name**: The name of the tmux session to delete
    
    This will terminate all processes in the session and remove it completely.
    """
    try:
        tmux_manager.kill_session(name)
        return SessionDeleteResponse(
            session_name=name,
            status="deleted"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Include MCP router
app.include_router(mcp_router)
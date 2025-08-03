from fastapi import FastAPI, HTTPException, Body, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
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
from .mcp_sse import sse_router

# Initialize FastAPI with metadata
app = FastAPI(
    title="Vibe Sessions API",
    summary="REST API for managing Vibe coding sessions",
    description="""
## Overview

This API provides a REST interface for managing Vibe coding sessions within a Docker container.
It allows MCP clients and external services to create and control Vibe sessions, send commands, and retrieve output.

## Features

* **Session Management**: Create, list, and delete Vibe sessions
* **Command Execution**: Send keys and commands to Vibe sessions
* **Output Retrieval**: Get terminal output from sessions
* **Claude Integration**: Default sessions run Claude CLI for AI-powered coding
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

# Add trusted host middleware to handle proxy headers properly
# This helps with GitHub Codespaces and other proxy environments
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Allow all hosts in development
)

# Configure app to handle proxy headers (for GitHub Codespaces)
# This ensures redirects use the proper forwarded host/protocol
if os.getenv("CODESPACES", "false").lower() == "true":
    app.root_path = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "")

tmux_manager = TmuxManager()

# Custom OpenAPI schema (no security scheme)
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
    # Remove any security definitions if present
    if "components" in openapi_schema and "securitySchemes" in openapi_schema["components"]:
        del openapi_schema["components"]["securitySchemes"]
    if "security" in openapi_schema:
        del openapi_schema["security"]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

# Override the openapi method (no arguments)
app.openapi = custom_openapi

@app.get(
    "/",
    response_model=StatusResponse,
    summary="Get container status",
    description="Returns the current status of the container including tmux version and Vibe session count",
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
    description="Returns a list of all active Vibe sessions",
    tags=["Sessions"],
    responses={
        200: {
            "description": "List of sessions",
            "model": SessionListResponse
        }
    }
)
async def list_sessions():
    """Get all active Vibe sessions.
    
    Returns a list of all Vibe sessions with their creation time and window count.
    """
    sessions = tmux_manager.list_sessions()
    session_infos = [SessionInfo(**session) for session in sessions]
    return SessionListResponse(sessions=session_infos)

@app.post(
    "/session",
    response_model=dict,
    summary="Create a new session",
    description="Creates a new Vibe session with optional name and startup command",
    tags=["Sessions"],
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
        }
    }
)
async def create_session(
    session: SessionCreate,
):
    """Create a new Vibe session.
    
    - **name**: Optional session name. If not provided, a unique name will be generated.
    - **command**: Command to run when session starts. Defaults to 'claude'.
    
    The Vibe session will be created in detached mode and the specified command will be executed.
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
    responses={
        200: {
            "description": "Session output retrieved",
            "model": SessionOutputResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        }
    }
)
async def get_session_output(
    name: str,
    lines: int = 100,
):
    """Get terminal output from a Vibe session.
    
    - **name**: The name of the Vibe session
    - **lines**: Number of lines to retrieve (default: 100)
    
    Returns the most recent terminal output from the specified Vibe session.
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
    description="Send keyboard input to a Vibe session",
    tags=["Sessions"],
    responses={
        200: {
            "description": "Keys sent successfully",
            "model": SendKeysResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        }
    }
)
async def send_keys_to_session(
    name: str,
    request: SendKeysRequest,
):
    """Send keyboard input to a Vibe session.
    
    - **name**: The name of the Vibe session
    - **keys**: The keys/text to send to the session
    - **enter**: Whether to send Enter key after the text (default: true)
    
    This endpoint simulates keyboard input in the specified Vibe session.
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
    description="Terminates and removes a Vibe session",
    tags=["Sessions"],
    responses={
        200: {
            "description": "Session deleted successfully",
            "model": SessionDeleteResponse
        },
        404: {
            "description": "Session not found",
            "model": ErrorResponse
        }
    }
)
async def delete_session(
    name: str,
):
    """Delete a Vibe session.
    
    - **name**: The name of the Vibe session to delete
    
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

# Include MCP router (commented out in favor of SSE)
# app.include_router(mcp_router)

# Include MCP SSE router for mcp-remote compatibility
app.include_router(sse_router)

@app.get(
    "/openapi.json",
    include_in_schema=False,
    summary="Get OpenAPI specification in JSON format",
    description="Returns the OpenAPI specification"
)
async def get_openapi_json():
    """Get the OpenAPI specification in JSON format."""
    return custom_openapi()

@app.get(
    "/openapi.yaml",
    include_in_schema=False,
    summary="Get OpenAPI specification in YAML format",
    description="Returns the OpenAPI specification"
)
async def get_openapi_yaml():
    """Get the OpenAPI specification in YAML format."""
    import yaml
    from fastapi.responses import Response
    
    openapi_schema = custom_openapi()
    yaml_content = yaml.dump(openapi_schema, sort_keys=False, default_flow_style=False)
    return Response(content=yaml_content, media_type="application/x-yaml")
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class SessionCreate(BaseModel):
    name: Optional[str] = Field(
        None,
        description="Session name. If not provided, a unique name will be generated",
        example="dev-session"
    )
    command: Optional[str] = Field(
        "claude",
        description="Command to run when session starts",
        example="claude"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "my-session",
                "command": "claude"
            }
        }


class SessionInfo(BaseModel):
    name: str = Field(..., description="Session name", example="my-session")
    created: str = Field(..., description="Creation timestamp", example="1754227008")
    windows: str = Field(..., description="Number of windows", example="1")


class SessionResponse(BaseModel):
    name: str = Field(..., description="Session name", example="my-session")
    command: str = Field(..., description="Command executed", example="claude")
    status: str = Field(..., description="Session status", example="created")


class SessionListResponse(BaseModel):
    sessions: List[SessionInfo] = Field(
        ..., 
        description="List of active tmux sessions"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "sessions": [
                    {
                        "name": "dev-session",
                        "created": "1754227008",
                        "windows": "2"
                    },
                    {
                        "name": "prod-session",
                        "created": "1754227100",
                        "windows": "1"
                    }
                ]
            }
        }


class SendKeysRequest(BaseModel):
    keys: str = Field(
        ...,
        description="Keys to send to the tmux session",
        example="ls -la"
    )
    enter: bool = Field(
        True,
        description="Whether to send Enter key after the keys",
        example=True
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "keys": "echo 'Hello World'",
                "enter": True
            }
        }


class SendKeysResponse(BaseModel):
    session_name: str = Field(..., description="Session name", example="my-session")
    keys_sent: str = Field(..., description="Keys that were sent", example="ls -la")
    enter: bool = Field(..., description="Whether Enter was sent", example=True)


class SessionOutputResponse(BaseModel):
    session_name: str = Field(..., description="Session name", example="my-session")
    lines: int = Field(..., description="Number of lines returned", example=50)
    output: List[str] = Field(
        ...,
        description="Terminal output lines",
        example=[
            "$ echo 'Hello World'",
            "Hello World",
            "$ "
        ]
    )


class SessionDeleteResponse(BaseModel):
    session_name: str = Field(..., description="Deleted session name", example="my-session")
    status: str = Field(..., description="Deletion status", example="deleted")


class StatusResponse(BaseModel):
    status: str = Field(..., description="Container status", example="running")
    timestamp: str = Field(..., description="Current timestamp", example="2025-08-03T13:19:42.178569")
    tmux_version: str = Field(..., description="tmux version", example="tmux 3.3a")
    sessions_count: int = Field(..., description="Number of active sessions", example=2)
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "running",
                "timestamp": "2025-08-03T13:19:42.178569",
                "tmux_version": "tmux 3.3a",
                "sessions_count": 2
            }
        }


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Error message", example="Session not found")
    
    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Session 'my-session' not found"
            }
        }
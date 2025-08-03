"""
MCP endpoints integrated directly into FastAPI
Provides Model Context Protocol access alongside regular REST API
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List
import json

from .tmux_manager import TmuxManager
from .models import SessionCreate, SendKeysRequest

# Create MCP router
mcp_router = APIRouter(prefix="/mcp", tags=["MCP"])

# Initialize tmux manager
tmux_manager = TmuxManager()

# MCP manifest endpoint
@mcp_router.get("", response_model=Dict[str, Any])
@mcp_router.get("/", response_model=Dict[str, Any])
async def get_mcp_manifest() -> Dict[str, Any]:
    """Get MCP server manifest with available tools"""
    return {
        "name": "Vibe Sessions MCP",
        "version": "1.0.0",
        "description": "Model Context Protocol server for Vibe coding sessions",
        "tools": {
            "get_status": {
                "description": "Get container status including tmux version and Vibe session count",
                "parameters": {}
            },
            "list_sessions": {
                "description": "List all active Vibe sessions",
                "parameters": {}
            },
            "create_session": {
                "description": "Create a new Vibe session",
                "parameters": {
                    "name": {
                        "type": "string",
                        "description": "Session name (optional)",
                        "required": False
                    },
                    "command": {
                        "type": "string", 
                        "description": "Command to run (optional, defaults to 'claude')",
                        "required": False
                    }
                }
            },
            "get_session_output": {
                "description": "Get terminal output from a Vibe session",
                "parameters": {
                    "name": {
                        "type": "string",
                        "description": "The name of the Vibe session",
                        "required": True
                    },
                    "lines": {
                        "type": "integer",
                        "description": "Number of lines to retrieve",
                        "default": 100,
                        "required": False
                    }
                }
            },
            "send_keys_to_session": {
                "description": "Send keyboard input to a Vibe session",
                "parameters": {
                    "name": {
                        "type": "string",
                        "description": "The name of the Vibe session",
                        "required": True
                    },
                    "keys": {
                        "type": "string",
                        "description": "The keys/text to send to the session",
                        "required": True
                    },
                    "enter": {
                        "type": "boolean",
                        "description": "Whether to send Enter key after the text",
                        "default": True,
                        "required": False
                    }
                }
            },
            "delete_session": {
                "description": "Delete a Vibe session",
                "parameters": {
                    "name": {
                        "type": "string",
                        "description": "The name of the Vibe session to delete",
                        "required": True
                    }
                }
            }
        }
    }

# MCP tool execution endpoint
@mcp_router.post("/execute")
async def execute_mcp_tool(request: Dict[str, Any]) -> Dict[str, Any]:
    """Execute an MCP tool with given parameters"""
    tool_name = request.get("tool")
    params = request.get("params", {})
    
    try:
        if tool_name == "get_status":
            return {
                "status": "running",
                "tmux_version": tmux_manager.get_tmux_version(),
                "sessions_count": len(tmux_manager.list_sessions())
            }
            
        elif tool_name == "list_sessions":
            sessions = tmux_manager.list_sessions()
            return {"sessions": sessions}
            
        elif tool_name == "create_session":
            session_info = tmux_manager.create_session(
                name=params.get("name"),
                command=params.get("command")
            )
            return {"session": session_info}
            
        elif tool_name == "get_session_output":
            if "name" not in params:
                raise ValueError("Session name is required")
            output = tmux_manager.get_session_output(
                params["name"], 
                params.get("lines", 100)
            )
            return {
                "session_name": params["name"],
                "lines": params.get("lines", 100),
                "output": output
            }
            
        elif tool_name == "send_keys_to_session":
            if "name" not in params or "keys" not in params:
                raise ValueError("Session name and keys are required")
            tmux_manager.send_keys(
                session_name=params["name"],
                keys=params["keys"],
                enter=params.get("enter", True)
            )
            return {
                "session_name": params["name"],
                "keys_sent": params["keys"],
                "enter": params.get("enter", True)
            }
            
        elif tool_name == "delete_session":
            if "name" not in params:
                raise ValueError("Session name is required")
            tmux_manager.kill_session(params["name"])
            return {
                "session_name": params["name"],
                "status": "deleted"
            }
            
        else:
            raise ValueError(f"Unknown tool: {tool_name}")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
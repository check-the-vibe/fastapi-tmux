"""
MCP Server-Sent Events (SSE) implementation for mcp-remote compatibility
"""

from fastapi import APIRouter, Request, Response, Depends
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator, Dict, Any
import json
import asyncio
import uuid
from datetime import datetime
import threading

from .tmux_manager import TmuxManager

# Create SSE router
sse_router = APIRouter(prefix="/mcp", tags=["MCP-SSE"])

# Initialize tmux manager
tmux_manager = TmuxManager()

# Store for pending responses with thread lock for safety
response_store: Dict[str, Any] = {}
response_store_lock = threading.Lock()

async def sse_generator(request: Request) -> AsyncGenerator[str, None]:
    """Generate Server-Sent Events for MCP communication"""
    client_id = str(uuid.uuid4())
    
    try:
        # Send initial connection event
        yield f"data: {json.dumps({'type': 'connection', 'clientId': client_id})}\n\n"
    except Exception as e:
        # Handle JSON serialization errors
        yield f"data: {json.dumps({'type': 'error', 'message': 'Failed to serialize connection event'})}\n\n"
        return
    
    try:
        while True:
            # Check if request wants to close
            try:
                if await request.is_disconnected():
                    break
            except Exception:
                # Handle disconnection check errors
                break
                
            # Check for pending responses for this client
            response = None
            with response_store_lock:
                if client_id in response_store:
                    response = response_store.pop(client_id)
            
            if response:
                try:
                    yield f"data: {json.dumps(response)}\n\n"
                except Exception as e:
                    # Handle JSON serialization errors
                    error_response = {
                        'type': 'error',
                        'message': f'Failed to serialize response: {str(e)}'
                    }
                    yield f"data: {json.dumps(error_response)}\n\n"
            
            # Small delay to prevent busy waiting
            await asyncio.sleep(0.1)
            
    except asyncio.CancelledError:
        # Handle task cancellation gracefully
        pass
    except Exception as e:
        # Handle any other unexpected errors
        try:
            error_response = {'type': 'error', 'message': f'SSE stream error: {str(e)}'}
            yield f"data: {json.dumps(error_response)}\n\n"
        except:
            pass
    finally:
        # Cleanup - ensure client_id is removed even if error occurs
        try:
            with response_store_lock:
                response_store.pop(client_id, None)
        except:
            pass

@sse_router.get("")
@sse_router.get("/")
async def mcp_sse_endpoint(request: Request):
    """SSE endpoint for MCP communication"""
    try:
        # Check if client wants SSE stream
        accept_header = request.headers.get("accept", "")
        if "text/event-stream" in accept_header:
            return StreamingResponse(
                sse_generator(request),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no",  # Disable Nginx buffering
                    "Transfer-Encoding": "chunked",
                }
            )
        else:
            # Return a regular response for non-SSE requests
            return {
                "type": "mcp-sse",
                "version": "1.0.0",
                "description": "MCP Server-Sent Events endpoint. Use Accept: text/event-stream header for SSE stream."
            }
    except Exception as e:
        # Handle any errors in SSE setup
        return {
            "error": f"Failed to establish SSE connection: {str(e)}",
            "type": "error"
        }

@sse_router.post("")
@sse_router.post("/")
async def mcp_post_endpoint(request_data: Dict[str, Any]):
    """Handle MCP requests via POST"""
    try:
        method = request_data.get("method")
        params = request_data.get("params", {})
        request_id = request_data.get("id")
        
        if not method:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32600,
                    "message": "Invalid request: missing method"
                }
            }
    except Exception as e:
        return {
            "jsonrpc": "2.0",
            "id": None,
            "error": {
                "code": -32700,
                "message": f"Parse error: {str(e)}"
            }
        }
    
    try:
        if method == "initialize":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "serverInfo": {
                        "name": "vibe-sessions-mcp",
                        "version": "1.0.0"
                    }
                }
            }
        
        elif method == "tools/list":
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": [
                        {
                            "name": "get_status",
                            "description": "Get container status including tmux version and Vibe session count",
                            "inputSchema": {
                                "type": "object",
                                "properties": {}
                            }
                        },
                        {
                            "name": "list_sessions",
                            "description": "List all active Vibe sessions",
                            "inputSchema": {
                                "type": "object",
                                "properties": {}
                            }
                        },
                        {
                            "name": "create_session",
                            "description": "Create a new Vibe session",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "Session name (optional)"
                                    },
                                    "command": {
                                        "type": "string",
                                        "description": "Command to run (optional, defaults to 'claude')"
                                    }
                                }
                            }
                        },
                        {
                            "name": "get_session_output",
                            "description": "Get terminal output from a Vibe session",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "The name of the Vibe session"
                                    },
                                    "lines": {
                                        "type": "integer",
                                        "description": "Number of lines to retrieve",
                                        "default": 100
                                    }
                                },
                                "required": ["name"]
                            }
                        },
                        {
                            "name": "send_keys_to_session",
                            "description": "Send keyboard input to a Vibe session",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "The name of the Vibe session"
                                    },
                                    "keys": {
                                        "type": "string",
                                        "description": "The keys/text to send to the session"
                                    },
                                    "enter": {
                                        "type": "boolean",
                                        "description": "Whether to send Enter key after the text",
                                        "default": True
                                    }
                                },
                                "required": ["name", "keys"]
                            }
                        },
                        {
                            "name": "delete_session",
                            "description": "Delete a Vibe session",
                            "inputSchema": {
                                "type": "object",
                                "properties": {
                                    "name": {
                                        "type": "string",
                                        "description": "The name of the Vibe session to delete"
                                    }
                                },
                                "required": ["name"]
                            }
                        }
                    ]
                }
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            
            try:
                if tool_name == "get_status":
                    result = {
                        "status": "running",
                        "tmux_version": tmux_manager.get_tmux_version(),
                        "sessions_count": len(tmux_manager.list_sessions())
                    }
                    
                elif tool_name == "list_sessions":
                    sessions = tmux_manager.list_sessions()
                    result = {"sessions": sessions}
                    
                elif tool_name == "create_session":
                    session_info = tmux_manager.create_session(
                        name=tool_args.get("name"),
                        command=tool_args.get("command")
                    )
                    result = {"session": session_info}
                    
                elif tool_name == "get_session_output":
                    if "name" not in tool_args:
                        raise ValueError("Session name is required")
                    output = tmux_manager.get_session_output(
                        tool_args["name"], 
                        tool_args.get("lines", 100)
                    )
                    result = {
                        "session_name": tool_args["name"],
                        "lines": tool_args.get("lines", 100),
                        "output": output
                    }
                    
                elif tool_name == "send_keys_to_session":
                    if "name" not in tool_args or "keys" not in tool_args:
                        raise ValueError("Session name and keys are required")
                    tmux_manager.send_keys(
                        session_name=tool_args["name"],
                        keys=tool_args["keys"],
                        enter=tool_args.get("enter", True)
                    )
                    result = {
                        "session_name": tool_args["name"],
                        "keys_sent": tool_args["keys"],
                        "enter": tool_args.get("enter", True)
                    }
                    
                elif tool_name == "delete_session":
                    if "name" not in tool_args:
                        raise ValueError("Session name is required")
                    tmux_manager.kill_session(tool_args["name"])
                    result = {
                        "session_name": tool_args["name"],
                        "status": "deleted"
                    }
                    
                else:
                    raise ValueError(f"Unknown tool: {tool_name}")
                
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, indent=2)
                            }
                        ]
                    }
                }
                    
            except Exception as e:
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                }
        
        elif method == "resources/list":
            # Return empty resources list for now
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "resources": []
                }
            }
        
        elif method == "prompts/list":
            # Return empty prompts list for now
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "prompts": []
                }
            }
        
        else:
            response = {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"Method not found: {method}"
                }
            }
            
    except Exception as e:
        response = {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32603,
                "message": f"Internal error: {str(e)}"
            }
        }
    
    return response

@sse_router.get("/sse")
async def mcp_sse_alternative(
    request: Request
):
    """Alternative SSE endpoint path for compatibility"""
    return await mcp_sse_endpoint(request)
import subprocess
import json
import uuid
from typing import List, Dict, Optional
import shlex


class TmuxManager:
    """Manages tmux sessions, windows, and panes"""
    
    def __init__(self):
        self.ensure_tmux_server()
    
    def ensure_tmux_server(self):
        """Ensure tmux server is running"""
        try:
            subprocess.run(["tmux", "start-server"], check=False)
        except Exception:
            pass
    
    def get_tmux_version(self) -> str:
        """Get tmux version"""
        try:
            result = subprocess.run(
                ["tmux", "-V"],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except Exception:
            return "unknown"
    
    def list_sessions(self) -> List[Dict[str, str]]:
        """List all tmux sessions"""
        try:
            result = subprocess.run(
                ["tmux", "list-sessions", "-F", "#{session_name}:#{session_created}:#{session_windows}"],
                capture_output=True,
                text=True,
                check=True
            )
            
            sessions = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    parts = line.split(':')
                    if len(parts) >= 3:
                        sessions.append({
                            "name": parts[0],
                            "created": parts[1],
                            "windows": parts[2]
                        })
            return sessions
        except subprocess.CalledProcessError:
            return []
    
    def create_session(self, name: Optional[str] = None, command: Optional[str] = "claude") -> Dict[str, str]:
        """Create a new tmux session"""
        if not name:
            name = f"session-{uuid.uuid4().hex[:8]}"
        
        # Check if session already exists
        existing = self.list_sessions()
        if any(s["name"] == name for s in existing):
            raise ValueError(f"Session '{name}' already exists")
        
        # Create new session
        cmd = ["tmux", "new-session", "-d", "-s", name]
        
        # Add startup command if provided
        if command:
            cmd.extend(["-c", "/workspaces/fastapi-tmux", command])
        
        try:
            subprocess.run(cmd, check=True)
            return {
                "name": name,
                "command": command,
                "status": "created"
            }
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to create session: {e}")
    
    def get_session_output(self, session_name: str, lines: int = 100) -> List[str]:
        """Get output from a tmux session"""
        # Check if session exists
        if not self._session_exists(session_name):
            raise ValueError(f"Session '{session_name}' not found")
        
        try:
            # Capture pane content
            result = subprocess.run(
                ["tmux", "capture-pane", "-t", f"{session_name}:0.0", "-p", "-S", f"-{lines}"],
                capture_output=True,
                text=True,
                check=True
            )
            
            # Split output into lines and filter empty lines at the end
            output_lines = result.stdout.split('\n')
            # Remove trailing empty lines but preserve content structure
            while output_lines and output_lines[-1] == '':
                output_lines.pop()
            
            return output_lines
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to capture output: {e}")
    
    def send_keys(self, session_name: str, keys: str, enter: bool = True):
        """Send keys to a tmux session"""
        if not self._session_exists(session_name):
            raise ValueError(f"Session '{session_name}' not found")
        
        try:
            # Send keys to the session
            cmd = ["tmux", "send-keys", "-t", f"{session_name}:0.0", keys]
            subprocess.run(cmd, check=True)
            
            # Send Enter key if requested
            if enter:
                subprocess.run(
                    ["tmux", "send-keys", "-t", f"{session_name}:0.0", "Enter"],
                    check=True
                )
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to send keys: {e}")
    
    def _session_exists(self, session_name: str) -> bool:
        """Check if a session exists"""
        sessions = self.list_sessions()
        return any(s["name"] == session_name for s in sessions)
    
    def kill_session(self, session_name: str):
        """Kill a tmux session"""
        if not self._session_exists(session_name):
            raise ValueError(f"Session '{session_name}' not found")
        
        try:
            subprocess.run(
                ["tmux", "kill-session", "-t", session_name],
                check=True
            )
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to kill session: {e}")
"""
Terminal command history capture for brAIn - AI Memory Layer.
Captures terminal commands and their outputs for semantic search.
"""

import os
import subprocess
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import shlex

from .config import config_manager


@dataclass
class TerminalCommand:
    """Represents a terminal command with context."""
    command: str
    working_directory: str
    timestamp: datetime
    exit_code: int
    output: str
    shell: str
    session_id: str


class TerminalCapture:
    """Captures terminal command history from various shells."""
    
    def __init__(self):
        self.config = config_manager.config
        self.commands: List[TerminalCommand] = []
    
    def capture_bash_history(self, days_back: int = 7) -> List[TerminalCommand]:
        """
        Capture bash command history.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of terminal commands
        """
        bash_history_path = Path.home() / ".bash_history"
        
        if not bash_history_path.exists():
            return []
        
        commands = []
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        try:
            with open(bash_history_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Parse bash history (format: command or timestamp:command)
            for line in lines[-1000:]:  # Last 1000 commands
                line = line.strip()
                if not line:
                    continue
                
                # Skip comments and empty lines
                if line.startswith('#') or not line:
                    continue
                
                # Parse timestamp if present (bash history with timestamps)
                if line.startswith('#') and ':' in line:
                    try:
                        timestamp_str = line[1:]  # Remove #
                        timestamp = datetime.fromtimestamp(int(timestamp_str))
                        if timestamp < cutoff_time:
                            continue
                    except (ValueError, OSError):
                        continue
                else:
                    # No timestamp, use current time as approximation
                    timestamp = datetime.now()
                
                # Extract command
                command = line
                if ':' in line and not line.startswith('#'):
                    # Handle timestamp:command format
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        try:
                            timestamp = datetime.fromtimestamp(int(parts[0]))
                            command = parts[1]
                        except (ValueError, OSError):
                            command = line
                
                # Skip very short commands
                if len(command.strip()) < 3:
                    continue
                
                terminal_cmd = TerminalCommand(
                    command=command,
                    working_directory=str(Path.home()),  # Approximate
                    timestamp=timestamp,
                    exit_code=0,  # Unknown
                    output="",  # Not available in history
                    shell="bash",
                    session_id="unknown"
                )
                commands.append(terminal_cmd)
            
        except Exception as e:
            print(f"Error reading bash history: {e}")
        
        return commands
    
    def capture_zsh_history(self, days_back: int = 7) -> List[TerminalCommand]:
        """
        Capture zsh command history.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of terminal commands
        """
        zsh_history_path = Path.home() / ".zsh_history"
        
        if not zsh_history_path.exists():
            return []
        
        commands = []
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        try:
            with open(zsh_history_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Parse zsh history (format: : timestamp:duration;command)
            for line in lines[-1000:]:  # Last 1000 commands
                line = line.strip()
                if not line:
                    continue
                
                # Skip comments and empty lines
                if not line.startswith(':'):
                    continue
                
                try:
                    # Parse zsh history format: : timestamp:duration;command
                    parts = line.split(';', 1)
                    if len(parts) != 2:
                        continue
                    
                    timestamp_part = parts[0][1:]  # Remove leading :
                    command = parts[1]
                    
                    # Extract timestamp
                    if ':' in timestamp_part:
                        timestamp_str = timestamp_part.split(':')[0]
                        timestamp = datetime.fromtimestamp(int(timestamp_str))
                        
                        if timestamp < cutoff_time:
                            continue
                    else:
                        timestamp = datetime.now()
                    
                    # Skip very short commands
                    if len(command.strip()) < 3:
                        continue
                    
                    terminal_cmd = TerminalCommand(
                        command=command,
                        working_directory=str(Path.home()),  # Approximate
                        timestamp=timestamp,
                        exit_code=0,  # Unknown
                        output="",  # Not available in history
                        shell="zsh",
                        session_id="unknown"
                    )
                    commands.append(terminal_cmd)
                    
                except (ValueError, IndexError):
                    continue
            
        except Exception as e:
            print(f"Error reading zsh history: {e}")
        
        return commands
    
    def capture_fish_history(self, days_back: int = 7) -> List[TerminalCommand]:
        """
        Capture fish shell command history.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of terminal commands
        """
        fish_history_path = Path.home() / ".local/share/fish/fish_history"
        
        if not fish_history_path.exists():
            return []
        
        commands = []
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        try:
            with open(fish_history_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Parse fish history (format: - cmd: command)
            current_command = None
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith('- cmd:'):
                    # Extract command
                    command = line[6:].strip()  # Remove '- cmd:'
                    
                    # Skip very short commands
                    if len(command) < 3:
                        continue
                    
                    terminal_cmd = TerminalCommand(
                        command=command,
                        working_directory=str(Path.home()),  # Approximate
                        timestamp=datetime.now(),  # Fish doesn't store timestamps in history
                        exit_code=0,  # Unknown
                        output="",  # Not available in history
                        shell="fish",
                        session_id="unknown"
                    )
                    commands.append(terminal_cmd)
            
        except Exception as e:
            print(f"Error reading fish history: {e}")
        
        return commands
    
    def capture_all_history(self, days_back: int = 7) -> List[TerminalCommand]:
        """
        Capture command history from all supported shells.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            Combined list of terminal commands
        """
        all_commands = []
        
        # Capture from different shells
        bash_commands = self.capture_bash_history(days_back)
        all_commands.extend(bash_commands)
        
        zsh_commands = self.capture_zsh_history(days_back)
        all_commands.extend(zsh_commands)
        
        fish_commands = self.capture_fish_history(days_back)
        all_commands.extend(fish_commands)
        
        # Sort by timestamp (most recent first)
        all_commands.sort(key=lambda x: x.timestamp, reverse=True)
        
        return all_commands
    
    def format_for_indexing(self, commands: List[TerminalCommand]) -> List[Dict[str, Any]]:
        """
        Format terminal commands for indexing.
        
        Args:
            commands: List of terminal commands
            
        Returns:
            List of formatted documents for indexing
        """
        documents = []
        
        for cmd in commands:
            # Create a text representation for indexing
            text = f"Ran command: {cmd.command}"
            
            # Add context based on command type
            if cmd.command.startswith('git '):
                text += f" (Git command in {cmd.working_directory})"
            elif cmd.command.startswith('python') or cmd.command.startswith('python3'):
                text += f" (Python execution)"
            elif cmd.command.startswith('npm ') or cmd.command.startswith('yarn '):
                text += f" (Node.js package management)"
            elif cmd.command.startswith('docker '):
                text += f" (Docker command)"
            elif cmd.command.startswith('ssh '):
                text += f" (SSH connection)"
            elif cmd.command.startswith('cd '):
                text += f" (Directory change)"
            elif 'install' in cmd.command.lower():
                text += f" (Installation command)"
            elif 'error' in cmd.command.lower() or 'fix' in cmd.command.lower():
                text += f" (Error handling or fix)"
            
            # Add timestamp context
            text += f" on {cmd.timestamp.strftime('%Y-%m-%d %H:%M')}"
            
            document = {
                "content": text,
                "metadata": {
                    "type": "terminal_command",
                    "file_path": cmd.working_directory,  # Use working directory as file_path
                    "file_name": cmd.command.split()[0] if cmd.command.split() else "unknown",
                    "command": cmd.command,
                    "working_directory": cmd.working_directory,
                    "timestamp": cmd.timestamp.isoformat(),
                    "exit_code": cmd.exit_code,
                    "shell": cmd.shell,
                    "session_id": cmd.session_id,
                    "source": f"{cmd.shell}_history"
                }
            }
            documents.append(document)
        
        return documents

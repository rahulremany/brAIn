"""
Application usage capture for brAIn - AI Memory Layer.
Captures application usage data for semantic search.
"""

import os
import subprocess
import json
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import psutil

from .config import config_manager


@dataclass
class AppUsage:
    """Represents application usage data."""
    app_name: str
    window_title: str
    start_time: datetime
    end_time: datetime
    duration_seconds: float
    process_id: int
    memory_usage: float
    cpu_usage: float


class AppUsageCapture:
    """Captures application usage data from the system."""
    
    def __init__(self):
        self.config = config_manager.config
        self.app_usage_data: List[AppUsage] = []
    
    def get_active_app_info(self) -> Optional[Dict[str, Any]]:
        """
        Get information about the currently active application.
        
        Returns:
            Dictionary with app information or None if not available
        """
        try:
            # Get the frontmost application on macOS
            if os.name == 'posix':  # macOS/Linux
                try:
                    # Use AppleScript to get frontmost app info
                    script = '''
                    tell application "System Events"
                        set frontApp to first application process whose frontmost is true
                        set appName to name of frontApp
                        set windowTitle to ""
                        try
                            set windowTitle to name of first window of frontApp
                        end try
                        return appName & "|" & windowTitle
                    end tell
                    '''
                    
                    result = subprocess.run(
                        ['osascript', '-e', script],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    
                    if result.returncode == 0:
                        app_info = result.stdout.strip()
                        if '|' in app_info:
                            app_name, window_title = app_info.split('|', 1)
                            return {
                                'app_name': app_name,
                                'window_title': window_title,
                                'timestamp': datetime.now()
                            }
                except (subprocess.TimeoutExpired, subprocess.CalledProcessError):
                    pass
            
            # Fallback: get process info
            try:
                # Get the process with the most recent activity
                processes = []
                for proc in psutil.process_iter(['pid', 'name', 'create_time', 'memory_info', 'cpu_percent']):
                    try:
                        proc_info = proc.info
                        if proc_info['name'] and proc_info['pid']:
                            processes.append(proc_info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                
                if processes:
                    # Sort by create time (most recent first)
                    processes.sort(key=lambda x: x['create_time'], reverse=True)
                    most_recent = processes[0]
                    
                    return {
                        'app_name': most_recent['name'],
                        'window_title': f"{most_recent['name']} - Process {most_recent['pid']}",
                        'timestamp': datetime.now(),
                        'process_id': most_recent['pid'],
                        'memory_usage': most_recent['memory_info'].rss if most_recent['memory_info'] else 0,
                        'cpu_usage': most_recent['cpu_percent'] or 0
                    }
            except Exception:
                pass
                
        except Exception as e:
            print(f"Error getting active app info: {e}")
        
        return None
    
    def capture_current_apps(self) -> List[Dict[str, Any]]:
        """
        Capture information about currently running applications.
        
        Returns:
            List of app information dictionaries
        """
        apps = []
        
        try:
            # Get all running processes
            for proc in psutil.process_iter(['pid', 'name', 'create_time', 'memory_info', 'cpu_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['name'] and proc_info['pid']:
                        # Filter out system processes and focus on user applications
                        app_name = proc_info['name']
                        
                        # Skip system processes
                        if any(skip in app_name.lower() for skip in [
                            'kernel', 'system', 'launchd', 'WindowServer', 'loginwindow',
                            'kextd', 'mds', 'mdworker', 'fseventsd', 'distnoted'
                        ]):
                            continue
                        
                        # Get window title if possible (macOS specific)
                        window_title = app_name
                        if os.name == 'posix':
                            try:
                                # Try to get window title using AppleScript
                                script = f'''
                                tell application "System Events"
                                    try
                                        set appProcess to first application process whose name is "{app_name}"
                                        set windowTitle to name of first window of appProcess
                                        return windowTitle
                                    on error
                                        return "{app_name}"
                                    end try
                                end tell
                                '''
                                
                                result = subprocess.run(
                                    ['osascript', '-e', script],
                                    capture_output=True,
                                    text=True,
                                    timeout=2
                                )
                                
                                if result.returncode == 0:
                                    window_title = result.stdout.strip() or app_name
                            except:
                                pass
                        
                        app_data = {
                            'app_name': app_name,
                            'window_title': window_title,
                            'timestamp': datetime.now(),
                            'process_id': proc_info['pid'],
                            'memory_usage': proc_info['memory_info'].rss if proc_info['memory_info'] else 0,
                            'cpu_usage': proc_info['cpu_percent'] or 0,
                            'create_time': proc_info['create_time']
                        }
                        apps.append(app_data)
                        
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
        except Exception as e:
            print(f"Error capturing app usage: {e}")
        
        return apps
    
    def get_app_usage_history(self, hours_back: int = 24) -> List[AppUsage]:
        """
        Get application usage history (simulated for now).
        In a real implementation, this would read from system logs or a monitoring service.
        
        Args:
            hours_back: Number of hours to look back
            
        Returns:
            List of app usage data
        """
        # For now, we'll simulate some app usage data
        # In a real implementation, this would read from system activity logs
        usage_data = []
        
        try:
            # Get current apps and create usage entries
            current_apps = self.capture_current_apps()
            
            # Create usage entries for the last few hours
            now = datetime.now()
            for i in range(min(len(current_apps), 10)):  # Limit to 10 apps
                app = current_apps[i]
                
                # Simulate usage over the last few hours
                start_time = now - timedelta(hours=hours_back - i, minutes=i*30)
                end_time = start_time + timedelta(minutes=15 + i*5)
                
                usage = AppUsage(
                    app_name=app['app_name'],
                    window_title=app['window_title'],
                    start_time=start_time,
                    end_time=end_time,
                    duration_seconds=(end_time - start_time).total_seconds(),
                    process_id=app['process_id'],
                    memory_usage=app['memory_usage'],
                    cpu_usage=app['cpu_usage']
                )
                usage_data.append(usage)
                
        except Exception as e:
            print(f"Error getting app usage history: {e}")
        
        return usage_data
    
    def format_for_indexing(self, usage_data: List[AppUsage]) -> List[Dict[str, Any]]:
        """
        Format application usage data for indexing.
        
        Args:
            usage_data: List of app usage data
            
        Returns:
            List of formatted documents for indexing
        """
        documents = []
        
        for usage in usage_data:
            # Create a text representation for indexing
            duration_minutes = usage.duration_seconds / 60
            
            text = f"Used {usage.app_name}"
            
            # Add context based on app type
            if "code" in usage.app_name.lower() or "vscode" in usage.app_name.lower():
                text += f" (Code Editor: {usage.window_title})"
            elif "chrome" in usage.app_name.lower() or "safari" in usage.app_name.lower():
                text += f" (Browser: {usage.window_title})"
            elif "terminal" in usage.app_name.lower() or "iterm" in usage.app_name.lower():
                text += f" (Terminal: {usage.window_title})"
            elif "finder" in usage.app_name.lower():
                text += f" (File Manager: {usage.window_title})"
            elif "slack" in usage.app_name.lower() or "discord" in usage.app_name.lower():
                text += f" (Communication: {usage.window_title})"
            elif "spotify" in usage.app_name.lower() or "music" in usage.app_name.lower():
                text += f" (Music: {usage.window_title})"
            elif "mail" in usage.app_name.lower() or "outlook" in usage.app_name.lower():
                text += f" (Email: {usage.window_title})"
            
            # Add duration and time context
            text += f" for {duration_minutes:.1f} minutes"
            text += f" from {usage.start_time.strftime('%H:%M')} to {usage.end_time.strftime('%H:%M')}"
            text += f" on {usage.start_time.strftime('%Y-%m-%d')}"
            
            document = {
                "content": text,
                "metadata": {
                    "type": "app_usage",
                    "file_path": usage.app_name,  # Use app name as file_path for compatibility
                    "file_name": usage.window_title,
                    "app_name": usage.app_name,
                    "window_title": usage.window_title,
                    "start_time": usage.start_time.isoformat(),
                    "end_time": usage.end_time.isoformat(),
                    "duration_seconds": usage.duration_seconds,
                    "duration_minutes": duration_minutes,
                    "process_id": usage.process_id,
                    "memory_usage": usage.memory_usage,
                    "cpu_usage": usage.cpu_usage,
                    "source": "app_usage_monitor"
                }
            }
            documents.append(document)
        
        return documents

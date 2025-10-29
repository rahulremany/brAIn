import psutil
import time
import json
import os
from typing import Dict, List, Any
from datetime import datetime


class FocusManager:
    def __init__(self, data_file: str = "focus_data.json"):
        self.data_file = data_file
        self.focus_sessions = self.load_sessions()
        self.current_app = None
        self.focus_start_time = None

    def load_sessions(self) -> List[Dict]:
        """Load focus sessions from file."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_sessions(self):
        """Save focus sessions to file."""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.focus_sessions, f, indent=2)
        except Exception as e:
            print(f"Error saving sessions: {e}")

    def get_current_app(self) -> str:
        """Get the currently active application."""
        try:
            # This is a simplified version; you might need platform-specific code
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name']:
                    return proc.info['name']
        except Exception:
            pass
        return "Unknown"

    def start_focus_session(self, app_name: str = None):
        """Start a focus session for a specific app."""
        if app_name is None:
            app_name = self.get_current_app()
        
        self.current_app = app_name
        self.focus_start_time = datetime.now()
        print(f"Started focus session for {app_name}")

    def end_focus_session(self):
        """End the current focus session."""
        if self.focus_start_time and self.current_app:
            duration = datetime.now() - self.focus_start_time
            session = {
                'app': self.current_app,
                'start_time': self.focus_start_time.isoformat(),
                'end_time': datetime.now().isoformat(),
                'duration': duration.total_seconds()
            }
            self.focus_sessions.append(session)
            print(f"Ended focus session for {self.current_app} (Duration: {duration})")
            self.current_app = None
            self.focus_start_time = None

    def get_focus_stats(self) -> Dict[str, Any]:
        """Get statistics about focus sessions."""
        if not self.focus_sessions:
            return {"total_sessions": 0, "total_time": 0, "apps": {}}
        
        total_time = sum(session['duration'] for session in self.focus_sessions)
        apps = {}
        for session in self.focus_sessions:
            app = session['app']
            if app not in apps:
                apps[app] = {'sessions': 0, 'total_time': 0}
            apps[app]['sessions'] += 1
            apps[app]['total_time'] += session['duration']
        
        return {
            "total_sessions": len(self.focus_sessions),
            "total_time": total_time,
            "apps": apps
        }

    def suggest_focus_improvements(self) -> List[str]:
        """Suggest improvements based on focus patterns."""
        suggestions = []
        stats = self.get_focus_stats()
        
        if stats['total_sessions'] > 0:
            avg_session_time = stats['total_time'] / stats['total_sessions']
            if avg_session_time < 300:  # Less than 5 minutes
                suggestions.append("Consider longer focus sessions for better productivity")
            
            if len(stats['apps']) > 5:
                suggestions.append("You're using many different apps. Consider focusing on fewer apps at a time")
        
        return suggestions

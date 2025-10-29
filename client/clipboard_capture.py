"""
Clipboard monitoring and history for brAIn - AI Memory Layer.
Captures clipboard content and maintains a history of copied items.
"""

import os
import subprocess
import json
import time
import threading
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import hashlib

from .config import config_manager


@dataclass
class ClipboardItem:
    """Represents a clipboard item with metadata."""
    content: str
    content_type: str  # 'text', 'url', 'code', 'file_path', etc.
    timestamp: datetime
    source_app: str
    length: int
    hash: str  # For deduplication


class ClipboardCapture:
    """Captures and manages clipboard content and history."""
    
    def __init__(self):
        self.config = config_manager.config
        self.clipboard_history: List[ClipboardItem] = []
        self.history_file = self.config.data_dir / "clipboard_history.json"
        self.max_history_size = 100  # Keep last 100 items
        self.is_monitoring = False
        self.monitor_thread = None
        self.last_clipboard_content = ""
        
        # Load existing history
        self._load_history()
    
    def _load_history(self):
        """Load clipboard history from file."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.clipboard_history = []
                    for item_data in data:
                        item = ClipboardItem(
                            content=item_data['content'],
                            content_type=item_data['content_type'],
                            timestamp=datetime.fromisoformat(item_data['timestamp']),
                            source_app=item_data['source_app'],
                            length=item_data['length'],
                            hash=item_data['hash']
                        )
                        self.clipboard_history.append(item)
            except Exception as e:
                print(f"Error loading clipboard history: {e}")
                self.clipboard_history = []
    
    def _save_history(self):
        """Save clipboard history to file."""
        try:
            # Convert to serializable format
            data = []
            for item in self.clipboard_history:
                data.append({
                    'content': item.content,
                    'content_type': item.content_type,
                    'timestamp': item.timestamp.isoformat(),
                    'source_app': item.source_app,
                    'length': item.length,
                    'hash': item.hash
                })
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving clipboard history: {e}")
    
    def _get_clipboard_content(self) -> Optional[str]:
        """Get current clipboard content."""
        try:
            if os.name == 'posix':  # macOS/Linux
                result = subprocess.run(
                    ['pbpaste'],
                    capture_output=True,
                    text=True,
                    timeout=1
                )
                if result.returncode == 0:
                    return result.stdout
            else:  # Windows
                import tkinter as tk
                root = tk.Tk()
                root.withdraw()
                try:
                    content = root.clipboard_get()
                    root.destroy()
                    return content
                except:
                    root.destroy()
                    return None
        except Exception as e:
            print(f"Error getting clipboard content: {e}")
            return None
    
    def _get_active_app(self) -> str:
        """Get the currently active application."""
        try:
            if os.name == 'posix':  # macOS
                script = '''
                tell application "System Events"
                    set frontApp to first application process whose frontmost is true
                    return name of frontApp
                end tell
                '''
                result = subprocess.run(
                    ['osascript', '-e', script],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    return result.stdout.strip()
        except Exception:
            pass
        return "Unknown"
    
    def _classify_content_type(self, content: str) -> str:
        """Classify the type of clipboard content."""
        content = content.strip()
        
        # URL detection
        if content.startswith(('http://', 'https://', 'ftp://', 'www.')):
            return 'url'
        
        # File path detection
        if os.path.exists(content) or content.startswith(('/', '~', './', '../')):
            return 'file_path'
        
        # Code detection (basic heuristics)
        code_indicators = [
            'def ', 'function ', 'class ', 'import ', 'from ',
            'if ', 'for ', 'while ', 'try:', 'catch',
            '{', '}', '()', '=>', '->', '::',
            'SELECT', 'INSERT', 'UPDATE', 'DELETE',
            '#!/', '<?php', '<script', '<html'
        ]
        if any(indicator in content for indicator in code_indicators):
            return 'code'
        
        # Email detection
        if '@' in content and '.' in content:
            return 'email'
        
        # Phone number detection (basic)
        if len(content) >= 10 and any(c.isdigit() for c in content):
            return 'phone'
        
        # Long text
        if len(content) > 200:
            return 'long_text'
        
        # Short text
        if len(content) < 50:
            return 'short_text'
        
        return 'text'
    
    def _create_clipboard_item(self, content: str) -> ClipboardItem:
        """Create a clipboard item from content."""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        content_type = self._classify_content_type(content)
        source_app = self._get_active_app()
        
        return ClipboardItem(
            content=content,
            content_type=content_type,
            timestamp=datetime.now(),
            source_app=source_app,
            length=len(content),
            hash=content_hash
        )
    
    def capture_current_clipboard(self) -> Optional[ClipboardItem]:
        """Capture current clipboard content and add to history."""
        content = self._get_clipboard_content()
        if not content or content == self.last_clipboard_content:
            return None
        
        self.last_clipboard_content = content
        
        # Create clipboard item
        item = self._create_clipboard_item(content)
        
        # Check for duplicates (same content in last 5 minutes)
        recent_items = [
            i for i in self.clipboard_history 
            if (datetime.now() - i.timestamp).total_seconds() < 300  # 5 minutes
        ]
        
        if any(i.hash == item.hash for i in recent_items):
            return None  # Skip duplicate
        
        # Add to history
        self.clipboard_history.append(item)
        
        # Keep only recent items
        if len(self.clipboard_history) > self.max_history_size:
            self.clipboard_history = self.clipboard_history[-self.max_history_size:]
        
        # Save to file
        self._save_history()
        
        return item
    
    def start_monitoring(self, interval: float = 2.0):
        """Start monitoring clipboard in background thread."""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_clipboard,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        print(f"📋 Clipboard monitoring started (interval: {interval}s)")
    
    def stop_monitoring(self):
        """Stop clipboard monitoring."""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        print("📋 Clipboard monitoring stopped")
    
    def _monitor_clipboard(self, interval: float):
        """Background thread to monitor clipboard."""
        while self.is_monitoring:
            try:
                self.capture_current_clipboard()
                time.sleep(interval)
            except Exception as e:
                print(f"Error in clipboard monitoring: {e}")
                time.sleep(interval)
    
    def get_recent_items(self, count: int = 10, content_type: Optional[str] = None) -> List[ClipboardItem]:
        """Get recent clipboard items."""
        items = self.clipboard_history[-count:] if count > 0 else self.clipboard_history
        
        if content_type:
            items = [item for item in items if item.content_type == content_type]
        
        return list(reversed(items))  # Most recent first
    
    def search_history(self, query: str) -> List[ClipboardItem]:
        """Search clipboard history for content containing query."""
        query_lower = query.lower()
        matches = []
        
        for item in self.clipboard_history:
            if query_lower in item.content.lower():
                matches.append(item)
        
        return list(reversed(matches))  # Most recent first
    
    def get_history_stats(self) -> Dict[str, Any]:
        """Get statistics about clipboard history."""
        if not self.clipboard_history:
            return {
                "total_items": 0,
                "content_types": {},
                "source_apps": {},
                "total_characters": 0,
                "oldest_item": None,
                "newest_item": None
            }
        
        content_types = {}
        source_apps = {}
        total_chars = 0
        
        for item in self.clipboard_history:
            content_types[item.content_type] = content_types.get(item.content_type, 0) + 1
            source_apps[item.source_app] = source_apps.get(item.source_app, 0) + 1
            total_chars += item.length
        
        return {
            "total_items": len(self.clipboard_history),
            "content_types": content_types,
            "source_apps": source_apps,
            "total_characters": total_chars,
            "oldest_item": self.clipboard_history[0].timestamp if self.clipboard_history else None,
            "newest_item": self.clipboard_history[-1].timestamp if self.clipboard_history else None
        }
    
    def format_for_indexing(self, items: List[ClipboardItem]) -> List[Dict[str, Any]]:
        """Format clipboard items for indexing."""
        documents = []
        
        for item in items:
            # Create a text representation for indexing
            text = f"Copied {item.content_type}: {item.content[:100]}"
            if len(item.content) > 100:
                text += "..."
            
            # Add context based on content type
            if item.content_type == 'url':
                text += f" (URL from {item.source_app})"
            elif item.content_type == 'code':
                text += f" (Code snippet from {item.source_app})"
            elif item.content_type == 'file_path':
                text += f" (File path from {item.source_app})"
            elif item.content_type == 'email':
                text += f" (Email address from {item.source_app})"
            else:
                text += f" (Text from {item.source_app})"
            
            # Add timestamp context
            text += f" on {item.timestamp.strftime('%Y-%m-%d %H:%M')}"
            
            document = {
                "content": text,
                "metadata": {
                    "type": "clipboard_item",
                    "file_path": item.source_app,  # Use source app as file_path for compatibility
                    "file_name": f"{item.content_type}_{item.timestamp.strftime('%H%M')}",
                    "clipboard_content": item.content,
                    "content_type": item.content_type,
                    "timestamp": item.timestamp.isoformat(),
                    "source_app": item.source_app,
                    "content_length": item.length,
                    "content_hash": item.hash,
                    "source": "clipboard_monitor"
                }
            }
            documents.append(document)
        
        return documents

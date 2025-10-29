"""
Browser history capture for brAIn - AI Memory Layer.
Captures Safari and Chrome browsing history for semantic search.
"""

import sqlite3
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import time

from .config import config_manager


@dataclass
class BrowserHistoryItem:
    """Represents a browser history item."""
    url: str
    title: str
    visit_time: datetime
    visit_count: int
    browser: str
    domain: str


class BrowserCapture:
    """Captures browser history from Safari and Chrome."""
    
    def __init__(self):
        self.config = config_manager.config
        self.history_items: List[BrowserHistoryItem] = []
    
    def capture_safari_history(self, days_back: int = 7) -> List[BrowserHistoryItem]:
        """
        Capture Safari browsing history.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of browser history items
        """
        safari_history_path = Path.home() / "Library/Safari/History.db"
        
        if not safari_history_path.exists():
            return []
        
        items = []
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        try:
            # Connect to Safari history database
            conn = sqlite3.connect(str(safari_history_path))
            cursor = conn.cursor()
            
            # Query for recent history
            query = """
            SELECT 
                h.url,
                h.title,
                h.visit_count,
                hv.visit_time,
                h.url
            FROM history_items h
            JOIN history_visits hv ON h.id = hv.history_item
            WHERE hv.visit_time > ?
            ORDER BY hv.visit_time DESC
            """
            
            # Convert datetime to Safari's timestamp format (seconds since 2001-01-01)
            safari_epoch = datetime(2001, 1, 1)
            cutoff_timestamp = (cutoff_time - safari_epoch).total_seconds()
            
            cursor.execute(query, (cutoff_timestamp,))
            
            for row in cursor.fetchall():
                url, title, visit_count, visit_time, _ = row
                
                # Convert Safari timestamp to datetime
                visit_datetime = safari_epoch + timedelta(seconds=visit_time)
                
                # Extract domain
                domain = self._extract_domain(url)
                
                item = BrowserHistoryItem(
                    url=url,
                    title=title or "Untitled",
                    visit_time=visit_datetime,
                    visit_count=visit_count or 1,
                    browser="Safari",
                    domain=domain
                )
                items.append(item)
            
            conn.close()
            
        except Exception as e:
            print(f"Error reading Safari history: {e}")
        
        return items
    
    def capture_chrome_history(self, days_back: int = 7) -> List[BrowserHistoryItem]:
        """
        Capture Chrome browsing history.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            List of browser history items
        """
        chrome_history_path = Path.home() / "Library/Application Support/Google/Chrome/Default/History"
        
        if not chrome_history_path.exists():
            return []
        
        items = []
        cutoff_time = datetime.now() - timedelta(days=days_back)
        
        try:
            # Chrome uses a locked database, so we need to copy it
            temp_path = chrome_history_path.parent / "History_temp"
            
            # Copy the database to avoid locking issues
            import shutil
            shutil.copy2(chrome_history_path, temp_path)
            
            conn = sqlite3.connect(str(temp_path))
            cursor = conn.cursor()
            
            # Query for recent history
            query = """
            SELECT 
                u.url,
                u.title,
                u.visit_count,
                v.visit_time
            FROM urls u
            JOIN visits v ON u.id = v.url
            WHERE v.visit_time > ?
            ORDER BY v.visit_time DESC
            """
            
            # Convert datetime to Chrome's timestamp format (microseconds since 1601-01-01)
            chrome_epoch = datetime(1601, 1, 1)
            cutoff_timestamp = (cutoff_time - chrome_epoch).total_seconds() * 1000000
            
            cursor.execute(query, (cutoff_timestamp,))
            
            for row in cursor.fetchall():
                url, title, visit_count, visit_time = row
                
                # Convert Chrome timestamp to datetime
                visit_datetime = chrome_epoch + timedelta(microseconds=visit_time)
                
                # Extract domain
                domain = self._extract_domain(url)
                
                item = BrowserHistoryItem(
                    url=url,
                    title=title or "Untitled",
                    visit_time=visit_datetime,
                    visit_count=visit_count or 1,
                    browser="Chrome",
                    domain=domain
                )
                items.append(item)
            
            conn.close()
            
            # Clean up temp file
            if temp_path.exists():
                temp_path.unlink()
            
        except Exception as e:
            print(f"Error reading Chrome history: {e}")
        
        return items
    
    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except Exception:
            return "unknown"
    
    def capture_all_history(self, days_back: int = 7) -> List[BrowserHistoryItem]:
        """
        Capture history from all supported browsers.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            Combined list of browser history items
        """
        all_items = []
        
        # Capture Safari history
        safari_items = self.capture_safari_history(days_back)
        all_items.extend(safari_items)
        
        # Capture Chrome history
        chrome_items = self.capture_chrome_history(days_back)
        all_items.extend(chrome_items)
        
        # Sort by visit time (most recent first)
        all_items.sort(key=lambda x: x.visit_time, reverse=True)
        
        return all_items
    
    def format_for_indexing(self, items: List[BrowserHistoryItem]) -> List[Dict[str, Any]]:
        """
        Format browser history items for indexing.
        
        Args:
            items: List of browser history items
            
        Returns:
            List of formatted documents for indexing
        """
        documents = []
        
        for item in items:
            # Create a text representation for indexing
            text = f"Visited {item.title} at {item.url} on {item.visit_time.strftime('%Y-%m-%d %H:%M')}"
            
            # Add context based on domain
            if "youtube.com" in item.domain:
                text += f" (YouTube video: {item.title})"
            elif "stackoverflow.com" in item.domain:
                text += f" (Stack Overflow: {item.title})"
            elif "github.com" in item.domain:
                text += f" (GitHub: {item.title})"
            elif "google.com" in item.domain:
                text += f" (Google search: {item.title})"
            
            document = {
                "content": text,
                "metadata": {
                    "type": "browser_history",
                    "file_path": item.url,  # Use URL as file_path for compatibility
                    "file_name": item.title,
                    "url": item.url,
                    "title": item.title,
                    "visit_time": item.visit_time.isoformat(),
                    "visit_count": item.visit_count,
                    "browser": item.browser,
                    "domain": item.domain,
                    "source": f"{item.browser}_history"
                }
            }
            documents.append(document)
        
        return documents

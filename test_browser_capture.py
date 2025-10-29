#!/usr/bin/env python3
"""
Test script for browser history capture functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.browser_capture import BrowserCapture
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def test_browser_capture():
    """Test browser capture with mock data."""
    
    print("🧠 Testing brAIn Browser History Capture")
    print("=" * 50)
    
    # Create mock browser history items
    mock_items = [
        {
            "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "title": "Rick Astley - Never Gonna Give You Up",
            "visit_time": datetime.now() - timedelta(hours=2),
            "visit_count": 1,
            "browser": "Safari",
            "domain": "youtube.com"
        },
        {
            "url": "https://stackoverflow.com/questions/12345/python-error-fix",
            "title": "How to fix Python AttributeError - Stack Overflow",
            "visit_time": datetime.now() - timedelta(hours=1),
            "visit_count": 1,
            "browser": "Chrome",
            "domain": "stackoverflow.com"
        },
        {
            "url": "https://github.com/user/repo/issues/123",
            "title": "Bug: Authentication not working · Issue #123 · user/repo",
            "visit_time": datetime.now() - timedelta(minutes=30),
            "visit_count": 1,
            "browser": "Safari",
            "domain": "github.com"
        }
    ]
    
    # Create browser capture instance
    browser_capture = BrowserCapture()
    
    # Format mock data for indexing
    from client.browser_capture import BrowserHistoryItem
    history_items = []
    for item in mock_items:
        history_item = BrowserHistoryItem(**item)
        history_items.append(history_item)
    
    # Format for indexing
    documents = browser_capture.format_for_indexing(history_items)
    
    print(f"📊 Mock browser history items: {len(documents)}")
    print()
    
    for i, doc in enumerate(documents, 1):
        print(f"{i}. {doc['content']}")
        print(f"   URL: {doc['metadata']['url']}")
        print(f"   Browser: {doc['metadata']['browser']}")
        print(f"   Time: {doc['metadata']['visit_time']}")
        print()
    
    # Test indexing
    print("🔄 Testing indexing...")
    try:
        indexer = BrainIndexer()
        stats = indexer.index_browser_history(7)
        
        print(f"✅ Indexing complete!")
        print(f"   Items processed: {stats['indexed_items']}")
        print(f"   Chunks created: {stats['total_chunks']}")
        
    except Exception as e:
        print(f"❌ Error during indexing: {e}")
    
    print()
    print("🧪 Test complete!")

if __name__ == "__main__":
    test_browser_capture()

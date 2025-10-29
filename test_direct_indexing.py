#!/usr/bin/env python3
"""
Direct test of browser history indexing with mock data.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.browser_capture import BrowserCapture, BrowserHistoryItem
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def test_direct_indexing():
    """Test direct indexing of mock browser data."""
    
    print("🧠 Testing Direct Browser History Indexing")
    print("=" * 50)
    
    # Create mock browser history items
    mock_items = [
        BrowserHistoryItem(
            url="https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            title="Rick Astley - Never Gonna Give You Up",
            visit_time=datetime.now() - timedelta(hours=2),
            visit_count=1,
            browser="Safari",
            domain="youtube.com"
        ),
        BrowserHistoryItem(
            url="https://stackoverflow.com/questions/12345/python-error-fix",
            title="How to fix Python AttributeError - Stack Overflow",
            visit_time=datetime.now() - timedelta(hours=1),
            visit_count=1,
            browser="Chrome",
            domain="stackoverflow.com"
        ),
        BrowserHistoryItem(
            url="https://github.com/user/repo/issues/123",
            title="Bug: Authentication not working · Issue #123 · user/repo",
            visit_time=datetime.now() - timedelta(minutes=30),
            visit_count=1,
            browser="Safari",
            domain="github.com"
        )
    ]
    
    # Create browser capture instance
    browser_capture = BrowserCapture()
    
    # Format for indexing
    documents = browser_capture.format_for_indexing(mock_items)
    
    print(f"📊 Mock browser history items: {len(documents)}")
    print()
    
    # Test indexing
    print("🔄 Testing direct indexing...")
    try:
        indexer = BrainIndexer()
        
        # Index each document directly
        chunks_added = 0
        for doc in documents:
            try:
                # Generate embedding
                embedding = indexer._generate_embedding(doc["content"])
                if not embedding:
                    print(f"❌ Failed to generate embedding for: {doc['metadata']['title']}")
                    continue
                
                # Generate unique ID
                chunk_id = f"browser_{hash(doc['metadata']['url'] + doc['metadata']['visit_time'])}"
                
                # Check if already exists
                if indexer._chunk_exists(chunk_id):
                    print(f"⏭️  Chunk already exists: {doc['metadata']['title']}")
                    continue
                
                # Store in ChromaDB
                indexer.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[doc["content"]],
                    metadatas=[doc["metadata"]]
                )
                
                chunks_added += 1
                print(f"✅ Indexed: {doc['metadata']['title']}")
                
            except Exception as e:
                print(f"❌ Error indexing {doc['metadata']['title']}: {e}")
        
        print(f"\n🎉 Direct indexing complete!")
        print(f"   Chunks added: {chunks_added}")
        
        # Test querying
        print(f"\n🔍 Testing queries...")
        
        # Test YouTube query
        print("Query: 'what youtube video did I watch'")
        retriever = indexer.retriever if hasattr(indexer, 'retriever') else None
        if not retriever:
            from client.retriever import BrainRetriever
            retriever = BrainRetriever()
        
        results = retriever.search("youtube video", top_k=3)
        print(f"Found {len(results)} results")
        for result in results:
            print(f"  - {result.content[:100]}...")
            print(f"    Score: {result.similarity_score:.3f}")
        
    except Exception as e:
        print(f"❌ Error during direct indexing: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("🧪 Direct test complete!")

if __name__ == "__main__":
    test_direct_indexing()

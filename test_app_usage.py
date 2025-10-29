#!/usr/bin/env python3
"""
Test script for app usage capture functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.app_usage_capture import AppUsageCapture, AppUsage
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def test_app_usage_capture():
    """Test app usage capture with mock data."""
    
    print("🧠 Testing brAIn App Usage Capture")
    print("=" * 50)
    
    # Create mock app usage data
    mock_usage = [
        AppUsage(
            app_name="Visual Studio Code",
            window_title="brAIn_app - Visual Studio Code",
            start_time=datetime.now() - timedelta(hours=2),
            end_time=datetime.now() - timedelta(hours=1, minutes=30),
            duration_seconds=1800,  # 30 minutes
            process_id=12345,
            memory_usage=512 * 1024 * 1024,  # 512 MB
            cpu_usage=15.5
        ),
        AppUsage(
            app_name="Google Chrome",
            window_title="Stack Overflow - How to fix Python error - Google Chrome",
            start_time=datetime.now() - timedelta(hours=1, minutes=30),
            end_time=datetime.now() - timedelta(hours=1),
            duration_seconds=1800,  # 30 minutes
            process_id=12346,
            memory_usage=256 * 1024 * 1024,  # 256 MB
            cpu_usage=8.2
        ),
        AppUsage(
            app_name="Terminal",
            window_title="Terminal — zsh — 80×24",
            start_time=datetime.now() - timedelta(hours=1),
            end_time=datetime.now() - timedelta(minutes=30),
            duration_seconds=1800,  # 30 minutes
            process_id=12347,
            memory_usage=64 * 1024 * 1024,  # 64 MB
            cpu_usage=2.1
        ),
        AppUsage(
            app_name="Spotify",
            window_title="Spotify",
            start_time=datetime.now() - timedelta(hours=3),
            end_time=datetime.now() - timedelta(hours=2, minutes=30),
            duration_seconds=1800,  # 30 minutes
            process_id=12348,
            memory_usage=128 * 1024 * 1024,  # 128 MB
            cpu_usage=5.0
        )
    ]
    
    # Create app usage capture instance
    app_capture = AppUsageCapture()
    
    # Format for indexing
    documents = app_capture.format_for_indexing(mock_usage)
    
    print(f"📊 Mock app usage data: {len(documents)}")
    print()
    
    for i, doc in enumerate(documents, 1):
        print(f"{i}. {doc['content']}")
        print(f"   App: {doc['metadata']['app_name']}")
        print(f"   Window: {doc['metadata']['window_title']}")
        print(f"   Duration: {doc['metadata']['duration_minutes']:.1f} minutes")
        print()
    
    # Test indexing
    print("🔄 Testing indexing...")
    try:
        indexer = BrainIndexer()
        
        # Index each document directly
        chunks_added = 0
        for doc in documents:
            try:
                # Generate embedding
                embedding = indexer._generate_embedding(doc["content"])
                if not embedding:
                    print(f"❌ Failed to generate embedding for: {doc['metadata']['app_name']}")
                    continue
                
                # Generate unique ID
                chunk_id = f"app_{hash(doc['metadata']['app_name'] + doc['metadata']['start_time'])}"
                
                # Check if already exists
                if indexer._chunk_exists(chunk_id):
                    print(f"⏭️  Chunk already exists: {doc['metadata']['app_name']}")
                    continue
                
                # Store in ChromaDB
                indexer.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[doc["content"]],
                    metadatas=[doc["metadata"]]
                )
                
                chunks_added += 1
                print(f"✅ Indexed: {doc['metadata']['app_name']}")
                
            except Exception as e:
                print(f"❌ Error indexing {doc['metadata']['app_name']}: {e}")
        
        print(f"\n🎉 Direct indexing complete!")
        print(f"   Chunks added: {chunks_added}")
        
        # Test querying
        print(f"\n🔍 Testing queries...")
        
        # Test VS Code query
        print("Query: 'what apps did I use for coding'")
        from client.retriever import BrainRetriever
        retriever = BrainRetriever()
        
        results = retriever.search("coding apps", top_k=3)
        print(f"Found {len(results)} results")
        for result in results:
            print(f"  - {result.content[:100]}...")
            print(f"    Score: {result.similarity_score:.3f}")
        
    except Exception as e:
        print(f"❌ Error during direct indexing: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("🧪 App usage test complete!")

if __name__ == "__main__":
    test_app_usage_capture()

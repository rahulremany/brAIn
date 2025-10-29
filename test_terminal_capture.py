#!/usr/bin/env python3
"""
Test script for terminal command capture functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.terminal_capture import TerminalCapture, TerminalCommand
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def test_terminal_capture():
    """Test terminal capture with mock data."""
    
    print("🧠 Testing brAIn Terminal Command Capture")
    print("=" * 50)
    
    # Create mock terminal commands
    mock_commands = [
        TerminalCommand(
            command="git clone https://github.com/user/repo.git",
            working_directory="/Users/rahulremany/Desktop",
            timestamp=datetime.now() - timedelta(hours=3),
            exit_code=0,
            output="Cloning into 'repo'...",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="python3 -m pip install -r requirements.txt",
            working_directory="/Users/rahulremany/Desktop/repo",
            timestamp=datetime.now() - timedelta(hours=2),
            exit_code=0,
            output="Successfully installed package-1.0.0",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="python3 setup.py install",
            working_directory="/Users/rahulremany/Desktop/repo",
            timestamp=datetime.now() - timedelta(hours=1),
            exit_code=0,
            output="running install...",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="git commit -m 'Fix authentication bug'",
            working_directory="/Users/rahulremany/Desktop/repo",
            timestamp=datetime.now() - timedelta(minutes=30),
            exit_code=0,
            output="[main abc1234] Fix authentication bug",
            shell="zsh",
            session_id="session_2"
        )
    ]
    
    # Create terminal capture instance
    terminal_capture = TerminalCapture()
    
    # Format for indexing
    documents = terminal_capture.format_for_indexing(mock_commands)
    
    print(f"📊 Mock terminal commands: {len(documents)}")
    print()
    
    for i, doc in enumerate(documents, 1):
        print(f"{i}. {doc['content']}")
        print(f"   Command: {doc['metadata']['command']}")
        print(f"   Shell: {doc['metadata']['shell']}")
        print(f"   Time: {doc['metadata']['timestamp']}")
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
                    print(f"❌ Failed to generate embedding for: {doc['metadata']['command']}")
                    continue
                
                # Generate unique ID
                chunk_id = f"terminal_{hash(doc['metadata']['command'] + doc['metadata']['timestamp'])}"
                
                # Check if already exists
                if indexer._chunk_exists(chunk_id):
                    print(f"⏭️  Chunk already exists: {doc['metadata']['command']}")
                    continue
                
                # Store in ChromaDB
                indexer.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[doc["content"]],
                    metadatas=[doc["metadata"]]
                )
                
                chunks_added += 1
                print(f"✅ Indexed: {doc['metadata']['command']}")
                
            except Exception as e:
                print(f"❌ Error indexing {doc['metadata']['command']}: {e}")
        
        print(f"\n🎉 Direct indexing complete!")
        print(f"   Chunks added: {chunks_added}")
        
        # Test querying
        print(f"\n🔍 Testing queries...")
        
        # Test git query
        print("Query: 'what git commands did I run'")
        from client.retriever import BrainRetriever
        retriever = BrainRetriever()
        
        results = retriever.search("git commands", top_k=3)
        print(f"Found {len(results)} results")
        for result in results:
            print(f"  - {result.content[:100]}...")
            print(f"    Score: {result.similarity_score:.3f}")
        
    except Exception as e:
        print(f"❌ Error during direct indexing: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("🧪 Terminal test complete!")

if __name__ == "__main__":
    test_terminal_capture()

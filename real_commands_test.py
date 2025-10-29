#!/usr/bin/env python3
"""
Test with real terminal commands from today.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.terminal_capture import TerminalCapture, TerminalCommand
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def real_commands_test():
    """Test with real terminal commands from today."""
    
    print("🧠 Real Commands Test")
    print("=" * 30)
    
    # Create real commands from your history
    real_commands = [
        TerminalCommand(
            command="cd Desktop",
            working_directory="/Users/rahulremany",
            timestamp=datetime.now() - timedelta(hours=2),
            exit_code=0,
            output="",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="gh repo clone AR3432/glowpick-reviews",
            working_directory="/Users/rahulremany/Desktop",
            timestamp=datetime.now() - timedelta(hours=1, minutes=45),
            exit_code=0,
            output="Cloning into 'glowpick-reviews'...",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="python3 -m client.chatbot_app",
            working_directory="/Users/rahulremany/Desktop/brAIn_app",
            timestamp=datetime.now() - timedelta(hours=1, minutes=30),
            exit_code=0,
            output="Starting chatbot app...",
            shell="zsh",
            session_id="session_1"
        ),
        TerminalCommand(
            command="brain daily",
            working_directory="/Users/rahulremany/Desktop/brAIn_app",
            timestamp=datetime.now() - timedelta(minutes=30),
            exit_code=0,
            output="Daily summary...",
            shell="zsh",
            session_id="session_2"
        )
    ]
    
    try:
        terminal_capture = TerminalCapture()
        
        # Format for indexing
        documents = terminal_capture.format_for_indexing(real_commands)
        
        print(f"📊 Real commands: {len(documents)}")
        for i, doc in enumerate(documents, 1):
            print(f"{i}. {doc['content']}")
        
        # Index them
        print(f"\n🔄 Indexing...")
        indexer = BrainIndexer()
        
        chunks_added = 0
        for doc in documents:
            try:
                embedding = indexer._generate_embedding(doc["content"])
                if embedding:
                    chunk_id = f"terminal_{hash(doc['metadata']['command'] + doc['metadata']['timestamp'])}"
                    
                    if not indexer._chunk_exists(chunk_id):
                        indexer.collection.add(
                            ids=[chunk_id],
                            embeddings=[embedding],
                            documents=[doc["content"]],
                            metadatas=[doc["metadata"]]
                        )
                        chunks_added += 1
                        print(f"✅ Indexed: {doc['metadata']['command']}")
                    else:
                        print(f"⏭️  Already exists: {doc['metadata']['command']}")
                        
            except Exception as e:
                print(f"❌ Error indexing {doc['metadata']['command']}: {e}")
        
        print(f"\n🎉 Indexed {chunks_added} new commands!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🧪 Real commands test complete!")

if __name__ == "__main__":
    real_commands_test()

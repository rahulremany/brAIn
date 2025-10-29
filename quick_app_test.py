#!/usr/bin/env python3
"""
Quick test of current app capture.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'client'))

from client.app_usage_capture import AppUsageCapture
from client.indexer import BrainIndexer
from datetime import datetime, timedelta

def quick_app_test():
    """Quick test of current app capture."""
    
    print("🧠 Quick App Usage Test")
    print("=" * 30)
    
    try:
        app_capture = AppUsageCapture()
        
        # Get current active app
        print("📱 Getting current active app...")
        current_app = app_capture.get_active_app_info()
        
        if current_app:
            print(f"✅ Current app: {current_app['app_name']}")
            print(f"   Window: {current_app['window_title']}")
            print(f"   Time: {current_app['timestamp']}")
            
            # Create a mock usage entry for the current app
            from client.app_usage_capture import AppUsage
            
            mock_usage = AppUsage(
                app_name=current_app['app_name'],
                window_title=current_app['window_title'],
                start_time=datetime.now() - timedelta(minutes=30),
                end_time=datetime.now(),
                duration_seconds=1800,  # 30 minutes
                process_id=current_app.get('process_id', 12345),
                memory_usage=current_app.get('memory_usage', 0),
                cpu_usage=current_app.get('cpu_usage', 0)
            )
            
            # Format and index
            documents = app_capture.format_for_indexing([mock_usage])
            
            print(f"\n📊 Formatted for indexing:")
            print(f"   Content: {documents[0]['content']}")
            
            # Index it
            print(f"\n🔄 Indexing...")
            indexer = BrainIndexer()
            
            doc = documents[0]
            embedding = indexer._generate_embedding(doc["content"])
            if embedding:
                chunk_id = f"app_{hash(doc['metadata']['app_name'] + doc['metadata']['start_time'])}"
                
                if not indexer._chunk_exists(chunk_id):
                    indexer.collection.add(
                        ids=[chunk_id],
                        embeddings=[embedding],
                        documents=[doc["content"]],
                        metadatas=[doc["metadata"]]
                    )
                    print(f"✅ Indexed: {doc['metadata']['app_name']}")
                else:
                    print(f"⏭️  Already exists: {doc['metadata']['app_name']}")
            else:
                print(f"❌ Failed to generate embedding")
                
        else:
            print("❌ Could not get current app info")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🧪 Quick test complete!")

if __name__ == "__main__":
    quick_app_test()

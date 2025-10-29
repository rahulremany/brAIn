"""
Unified storage system for brAIn - AI Memory Layer.
Integrates all data sources into a single, queryable ChromaDB with enhanced metadata.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import hashlib

import chromadb
from chromadb.config import Settings
import openai

from .config import config_manager


@dataclass
class UnifiedMetadata:
    """Unified metadata structure for all data sources."""
    # Core identification
    source_type: str  # 'file', 'browser', 'terminal', 'app', 'clipboard'
    source_id: str    # Unique identifier for this item
    timestamp: datetime
    
    # Content information
    content_type: str  # 'text', 'code', 'url', 'command', etc.
    content_hash: str  # Hash of the content for deduplication
    
    # Source-specific metadata
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    chunk_index: Optional[int] = None
    
    # Browser metadata
    url: Optional[str] = None
    title: Optional[str] = None
    domain: Optional[str] = None
    
    # Terminal metadata
    command: Optional[str] = None
    shell: Optional[str] = None
    working_directory: Optional[str] = None
    
    # App metadata
    app_name: Optional[str] = None
    window_title: Optional[str] = None
    duration_seconds: Optional[int] = None
    
    # Clipboard metadata
    clipboard_content: Optional[str] = None
    source_app: Optional[str] = None
    
    # Universal metadata
    tags: List[str] = None
    importance_score: float = 0.0
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.last_accessed is None:
            self.last_accessed = self.timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for ChromaDB storage."""
        data = asdict(self)
        # Convert datetime objects to ISO strings
        data['timestamp'] = self.timestamp.isoformat()
        data['last_accessed'] = self.last_accessed.isoformat() if self.last_accessed else ""
        
        # Clean data for ChromaDB (no None values, no lists)
        cleaned_data = {}
        for key, value in data.items():
            if value is None:
                cleaned_data[key] = ""  # Use empty string instead of None
            elif isinstance(value, list):
                cleaned_data[key] = ",".join(str(v) for v in value)  # Convert list to comma-separated string
            else:
                cleaned_data[key] = value
        
        return cleaned_data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UnifiedMetadata':
        """Create from dictionary loaded from ChromaDB."""
        # Convert ISO strings back to datetime objects
        if isinstance(data.get('timestamp'), str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        if isinstance(data.get('last_accessed'), str):
            data['last_accessed'] = datetime.fromisoformat(data['last_accessed'])
        return cls(**data)


class UnifiedStorage:
    """Unified storage system that integrates all data sources."""
    
    def __init__(self):
        self.config = config_manager.config
        self.client = None
        self.collection = None
        self._initialize_client()
        
        # Statistics
        self.stats = {
            'total_items': 0,
            'by_source_type': {},
            'by_content_type': {},
            'last_updated': None
        }
        
        # Initialize OpenAI client
        if config_manager.get_api_key():
            openai.api_key = config_manager.get_api_key()
    
    def _initialize_client(self):
        """Initialize ChromaDB client and collection."""
        try:
            # Create ChromaDB client
            self.client = chromadb.PersistentClient(
                path=str(self.config.chroma_path),
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="unified_memory",
                metadata={"description": "brAIn unified memory layer"}
            )
            
        except Exception as e:
            raise Exception(f"Failed to initialize ChromaDB: {e}")
    
    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text using OpenAI."""
        try:
            response = openai.embeddings.create(
                model=self.config.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return None
    
    def _create_unified_id(self, source_type: str, source_id: str, content_hash: str) -> str:
        """Create a unified ID for any data source."""
        return f"{source_type}_{source_id}_{content_hash[:8]}"
    
    def _extract_domain(self, url: str) -> Optional[str]:
        """Extract domain from URL."""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return None
    
    def _classify_content_type(self, content: str, source_type: str, metadata: Dict[str, Any]) -> str:
        """Classify content type based on content and metadata."""
        content_lower = content.lower().strip()
        
        # Source-specific classification
        if source_type == 'browser':
            return 'url'
        elif source_type == 'terminal':
            return 'command'
        elif source_type == 'app':
            return 'app_session'
        elif source_type == 'clipboard':
            if content_lower.startswith(('http://', 'https://', 'www.')):
                return 'url'
            elif any(keyword in content_lower for keyword in ['def ', 'function ', 'class ', 'import ', 'from ']):
                return 'code'
            elif len(content) > 200:
                return 'long_text'
            else:
                return 'text'
        elif source_type == 'file':
            # File-based classification
            if metadata.get('file_name', '').endswith(('.py', '.js', '.ts', '.java', '.cpp', '.c')):
                return 'code'
            elif metadata.get('file_name', '').endswith(('.md', '.txt', '.rst')):
                return 'documentation'
            elif metadata.get('file_name', '').endswith(('.json', '.yaml', '.yml', '.xml')):
                return 'config'
            else:
                return 'text'
        
        return 'text'
    
    def _calculate_importance_score(self, content: str, source_type: str, metadata: Dict[str, Any]) -> float:
        """Calculate importance score for content."""
        score = 0.0
        
        # Base score by source type
        source_scores = {
            'browser': 0.7,
            'terminal': 0.8,
            'app': 0.5,
            'clipboard': 0.6,
            'file': 0.9
        }
        score += source_scores.get(source_type, 0.5)
        
        # Content length factor
        if len(content) > 1000:
            score += 0.1
        elif len(content) < 50:
            score -= 0.1
        
        # Special content types
        if 'error' in content.lower() or 'exception' in content.lower():
            score += 0.2  # Errors are important
        if 'todo' in content.lower() or 'fixme' in content.lower():
            score += 0.1  # TODOs are important
        
        # Recency factor (newer content is more important)
        if metadata.get('timestamp'):
            age_hours = (datetime.now() - metadata['timestamp']).total_seconds() / 3600
            if age_hours < 24:
                score += 0.1
            elif age_hours > 168:  # 1 week
                score -= 0.1
        
        return min(1.0, max(0.0, score))
    
    def store_item(self, content: str, source_type: str, source_id: str, 
                   metadata: Dict[str, Any]) -> bool:
        """Store an item in unified storage."""
        try:
            # Create content hash
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            # Create unified ID
            unified_id = self._create_unified_id(source_type, source_id, content_hash)
            
            # Check if already exists
            existing = self.collection.get(ids=[unified_id])
            if existing['ids']:
                # Update access count and last accessed
                existing_metadata = existing['metadatas'][0]
                existing_metadata['access_count'] = existing_metadata.get('access_count', 0) + 1
                existing_metadata['last_accessed'] = datetime.now().isoformat()
                
                self.collection.update(
                    ids=[unified_id],
                    metadatas=[existing_metadata]
                )
                return False  # Already existed
            
            # Classify content type
            content_type = self._classify_content_type(content, source_type, metadata)
            
            # Calculate importance score
            importance_score = self._calculate_importance_score(content, source_type, metadata)
            
            # Create unified metadata
            unified_metadata = UnifiedMetadata(
                source_type=source_type,
                source_id=source_id,
                timestamp=metadata.get('timestamp', datetime.now()),
                content_type=content_type,
                content_hash=content_hash,
                importance_score=importance_score,
                access_count=1,
                last_accessed=datetime.now()
            )
            
            # Add source-specific metadata
            if source_type == 'file':
                unified_metadata.file_path = metadata.get('file_path')
                unified_metadata.file_name = metadata.get('file_name')
                unified_metadata.chunk_index = metadata.get('chunk_index')
            elif source_type == 'browser':
                unified_metadata.url = metadata.get('url')
                unified_metadata.title = metadata.get('title')
                unified_metadata.domain = self._extract_domain(metadata.get('url', ''))
            elif source_type == 'terminal':
                unified_metadata.command = metadata.get('command')
                unified_metadata.shell = metadata.get('shell')
                unified_metadata.working_directory = metadata.get('working_directory')
            elif source_type == 'app':
                unified_metadata.app_name = metadata.get('app_name')
                unified_metadata.window_title = metadata.get('window_title')
                unified_metadata.duration_seconds = metadata.get('duration_seconds')
            elif source_type == 'clipboard':
                unified_metadata.clipboard_content = metadata.get('clipboard_content')
                unified_metadata.source_app = metadata.get('source_app')
            
            # Generate embedding
            embedding = self._generate_embedding(content)
            if not embedding:
                return False
            
            # Store in ChromaDB
            self.collection.add(
                ids=[unified_id],
                embeddings=[embedding],
                documents=[content],
                metadatas=[unified_metadata.to_dict()]
            )
            
            # Update statistics
            self._update_stats(source_type, content_type)
            
            return True
            
        except Exception as e:
            print(f"Error storing item: {e}")
            return False
    
    def search(self, query: str, top_k: int = 5, 
               source_types: Optional[List[str]] = None,
               content_types: Optional[List[str]] = None,
               time_range: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Search across all data sources."""
        try:
            # Generate query embedding
            query_embedding = self._generate_embedding(query)
            if not query_embedding:
                return []
            
            # Build where clause for filtering
            where_clause = {}
            if source_types:
                where_clause['source_type'] = {"$in": source_types}
            if content_types:
                where_clause['content_type'] = {"$in": content_types}
            
            # Search
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause if where_clause else None
            )
            
            # Process results
            search_results = []
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            )):
                # Update access count
                metadata['access_count'] = metadata.get('access_count', 0) + 1
                metadata['last_accessed'] = datetime.now().isoformat()
                
                # Update in database
                self.collection.update(
                    ids=[results['ids'][0][i]],
                    metadatas=[metadata]
                )
                
                search_results.append({
                    'content': doc,
                    'metadata': metadata,
                    'similarity': 1 - distance,  # Convert distance to similarity
                    'id': results['ids'][0][i]
                })
            
            return search_results
            
        except Exception as e:
            print(f"Error during search: {e}")
            return []
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive statistics about stored data."""
        try:
            # Get all items
            all_items = self.collection.get()
            
            stats = {
                'total_items': len(all_items['ids']),
                'by_source_type': {},
                'by_content_type': {},
                'by_domain': {},
                'by_app': {},
                'recent_activity': {},
                'most_accessed': [],
                'last_updated': datetime.now().isoformat()
            }
            
            # Process all items
            for metadata in all_items['metadatas']:
                source_type = metadata.get('source_type', 'unknown')
                content_type = metadata.get('content_type', 'unknown')
                
                # Count by source type
                stats['by_source_type'][source_type] = stats['by_source_type'].get(source_type, 0) + 1
                
                # Count by content type
                stats['by_content_type'][content_type] = stats['by_content_type'].get(content_type, 0) + 1
                
                # Count by domain (for browser items)
                if source_type == 'browser' and metadata.get('domain'):
                    domain = metadata['domain']
                    stats['by_domain'][domain] = stats['by_domain'].get(domain, 0) + 1
                
                # Count by app (for app items)
                if source_type == 'app' and metadata.get('app_name'):
                    app_name = metadata['app_name']
                    stats['by_app'][app_name] = stats['by_app'].get(app_name, 0) + 1
                
                # Track recent activity
                timestamp = metadata.get('timestamp')
                if timestamp:
                    try:
                        if isinstance(timestamp, str):
                            timestamp = datetime.fromisoformat(timestamp)
                        date_str = timestamp.strftime('%Y-%m-%d')
                        stats['recent_activity'][date_str] = stats['recent_activity'].get(date_str, 0) + 1
                    except:
                        pass
                
                # Track most accessed
                access_count = metadata.get('access_count', 0)
                if access_count > 0:
                    stats['most_accessed'].append({
                        'id': metadata.get('source_id', 'unknown'),
                        'source_type': source_type,
                        'access_count': access_count,
                        'content_preview': metadata.get('content', '')[:100]
                    })
            
            # Sort most accessed
            stats['most_accessed'].sort(key=lambda x: x['access_count'], reverse=True)
            stats['most_accessed'] = stats['most_accessed'][:10]
            
            return stats
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
    
    def _update_stats(self, source_type: str, content_type: str):
        """Update internal statistics."""
        self.stats['total_items'] += 1
        self.stats['by_source_type'][source_type] = self.stats['by_source_type'].get(source_type, 0) + 1
        self.stats['by_content_type'][content_type] = self.stats['by_content_type'].get(content_type, 0) + 1
        self.stats['last_updated'] = datetime.now()
    
    def migrate_existing_data(self) -> Dict[str, int]:
        """Migrate existing data from individual collections to unified storage."""
        migration_stats = {
            'files_migrated': 0,
            'browser_items_migrated': 0,
            'terminal_commands_migrated': 0,
            'app_sessions_migrated': 0,
            'clipboard_items_migrated': 0,
            'errors': 0
        }
        
        try:
            # Get all existing collections
            collections = self.client.list_collections()
            
            for collection in collections:
                collection_name = collection.name
                
                if collection_name == 'unified_memory':
                    continue  # Skip unified collection
                
                print(f"Migrating collection: {collection_name}")
                
                # Get all items from collection
                items = collection.get()
                
                for i, (doc, metadata, doc_id) in enumerate(zip(
                    items['documents'],
                    items['metadatas'],
                    items['ids']
                )):
                    try:
                        # Determine source type from collection name
                        if 'file' in collection_name.lower():
                            source_type = 'file'
                            source_id = metadata.get('file_path', f'file_{i}')
                        elif 'browser' in collection_name.lower():
                            source_type = 'browser'
                            source_id = metadata.get('url', f'browser_{i}')
                        elif 'terminal' in collection_name.lower():
                            source_type = 'terminal'
                            source_id = metadata.get('command', f'terminal_{i}')
                        elif 'app' in collection_name.lower():
                            source_type = 'app'
                            source_id = metadata.get('app_name', f'app_{i}')
                        elif 'clipboard' in collection_name.lower():
                            source_type = 'clipboard'
                            source_id = metadata.get('content_hash', f'clipboard_{i}')
                        else:
                            continue
                        
                        # Store in unified collection
                        success = self.store_item(doc, source_type, source_id, metadata)
                        
                        if success:
                            migration_stats[f'{source_type}s_migrated'] += 1
                        else:
                            migration_stats['errors'] += 1
                            
                    except Exception as e:
                        print(f"Error migrating item {i} from {collection_name}: {e}")
                        migration_stats['errors'] += 1
            
            print(f"Migration complete: {migration_stats}")
            return migration_stats
            
        except Exception as e:
            print(f"Error during migration: {e}")
            migration_stats['errors'] += 1
            return migration_stats
    
    def clear_all_data(self):
        """Clear all data from unified storage."""
        try:
            self.client.delete_collection("unified_memory")
            self._initialize_client()
            self.stats = {
                'total_items': 0,
                'by_source_type': {},
                'by_content_type': {},
                'last_updated': None
            }
            print("✅ All data cleared from unified storage")
        except Exception as e:
            print(f"Error clearing data: {e}")

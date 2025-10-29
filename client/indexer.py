"""
Intelligent file indexing for brAIn - AI Memory Layer.
Handles file scanning, text extraction, chunking, and embedding generation.
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Generator
from datetime import datetime, timedelta
import openai
from rich.console import Console
from rich.progress import Progress, TaskID

from .config import config_manager
from .utils import clean_text, chunk_text, get_file_type
from .browser_capture import BrowserCapture
from .terminal_capture import TerminalCapture
from .app_usage_capture import AppUsageCapture
from .clipboard_capture import ClipboardCapture
from .unified_storage import UnifiedStorage


class BrainIndexer:
    """Intelligent file indexer for brAIn memory layer."""
    
    def __init__(self):
        self.config = config_manager.config
        self.console = Console()
        
        # Initialize OpenAI client
        if config_manager.get_api_key():
            openai.api_key = config_manager.get_api_key()
        
        # Initialize unified storage (this handles ChromaDB)
        self.unified_storage = UnifiedStorage()
        
        # Initialize capture systems
        self.browser_capture = BrowserCapture()
        self.terminal_capture = TerminalCapture()
        self.app_usage_capture = AppUsageCapture()
        self.clipboard_capture = ClipboardCapture()
    
    def index_directory(self, directory_path: str, recursive: bool = True, force: bool = False) -> Dict[str, Any]:
        """
        Index all files in a directory.
        
        Args:
            directory_path: Path to directory to index
            recursive: Whether to index subdirectories
            force: Whether to reindex existing files
            
        Returns:
            Dictionary with indexing statistics
        """
        directory = Path(directory_path)
        if not directory.exists():
            raise ValueError(f"Directory does not exist: {directory_path}")
        
        stats = {
            "total_files": 0,
            "indexed_files": 0,
            "skipped_files": 0,
            "failed_files": 0,
            "total_chunks": 0
        }
        
        # Get all files to process
        files_to_process = self._get_files_to_index(directory, recursive)
        stats["total_files"] = len(files_to_process)
        
        if not files_to_process:
            self.console.print("No files found to index.", style="yellow")
            return stats
        
        # Process files with progress bar
        with Progress() as progress:
            task = progress.add_task("Indexing files...", total=len(files_to_process))
            
            for file_path in files_to_process:
                try:
                    chunks_added = self._index_file(file_path)
                    if chunks_added > 0:
                        stats["indexed_files"] += 1
                        stats["total_chunks"] += chunks_added
                    else:
                        stats["skipped_files"] += 1
                        
                except Exception as e:
                    self.console.print(f"Failed to index {file_path}: {e}", style="red")
                    stats["failed_files"] += 1
                
                progress.advance(task)
        
        # Print summary
        self.console.print(f"\n[green]Indexing complete![/green]")
        self.console.print(f"Files processed: {stats['indexed_files']}")
        self.console.print(f"Chunks created: {stats['total_chunks']}")
        if stats["failed_files"] > 0:
            self.console.print(f"Failed: {stats['failed_files']}", style="red")
        
        return stats
    
    def index_browser_history(self, days_back: int = 7) -> Dict[str, Any]:
        """
        Index browser history from Safari and Chrome.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            Dictionary with indexing statistics
        """
        stats = {
            "total_items": 0,
            "indexed_items": 0,
            "failed_items": 0,
            "total_chunks": 0
        }
        
        try:
            # Capture browser history
            history_items = self.browser_capture.capture_all_history(days_back)
            stats["total_items"] = len(history_items)
            
            if not history_items:
                self.console.print("No browser history found.", style="yellow")
                return stats
            
            # Format for indexing
            documents = self.browser_capture.format_for_indexing(history_items)
            
            # Index each document
            chunks_added = 0
            for doc in documents:
                try:
                    # Generate embedding
                    embedding = self._generate_embedding(doc["content"])
                    if not embedding:
                        stats["failed_items"] += 1
                        continue
                    
                    # Generate unique ID
                    chunk_id = f"browser_{hash(doc['metadata']['url'] + doc['metadata']['visit_time'])}"
                    
                    # Check if already exists
                    if self._chunk_exists(chunk_id):
                        continue
                    
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[chunk_id],
                        embeddings=[embedding],
                        documents=[doc["content"]],
                        metadatas=[doc["metadata"]]
                    )
                    
                    chunks_added += 1
                    stats["indexed_items"] += 1
                    
                except Exception as e:
                    self.console.print(f"Error indexing browser item: {e}", style="red")
                    stats["failed_items"] += 1
            
            stats["total_chunks"] = chunks_added
            
            # Print summary
            self.console.print(f"\n[green]Browser history indexing complete![/green]")
            self.console.print(f"Items processed: {stats['indexed_items']}")
            self.console.print(f"Chunks created: {stats['total_chunks']}")
            if stats["failed_items"] > 0:
                self.console.print(f"Failed: {stats['failed_items']}", style="red")
            
        except Exception as e:
            self.console.print(f"Error during browser history indexing: {e}", style="red")
        
        return stats
    
    def index_terminal_history(self, days_back: int = 7) -> Dict[str, Any]:
        """
        Index terminal command history from various shells.
        
        Args:
            days_back: Number of days to look back
            
        Returns:
            Dictionary with indexing statistics
        """
        stats = {
            "total_commands": 0,
            "indexed_commands": 0,
            "failed_commands": 0,
            "total_chunks": 0
        }
        
        try:
            # Capture terminal history
            commands = self.terminal_capture.capture_all_history(days_back)
            stats["total_commands"] = len(commands)
            
            if not commands:
                self.console.print("No terminal history found.", style="yellow")
                return stats
            
            # Format for indexing
            documents = self.terminal_capture.format_for_indexing(commands)
            
            # Index each document
            chunks_added = 0
            for doc in documents:
                try:
                    # Generate embedding
                    embedding = self._generate_embedding(doc["content"])
                    if not embedding:
                        stats["failed_commands"] += 1
                        continue
                    
                    # Generate unique ID
                    chunk_id = f"terminal_{hash(doc['metadata']['command'] + doc['metadata']['timestamp'])}"
                    
                    # Check if already exists
                    if self._chunk_exists(chunk_id):
                        continue
                    
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[chunk_id],
                        embeddings=[embedding],
                        documents=[doc["content"]],
                        metadatas=[doc["metadata"]]
                    )
                    
                    chunks_added += 1
                    stats["indexed_commands"] += 1
                    
                except Exception as e:
                    self.console.print(f"Error indexing terminal command: {e}", style="red")
                    stats["failed_commands"] += 1
            
            stats["total_chunks"] = chunks_added
            
            # Print summary
            self.console.print(f"\n[green]Terminal history indexing complete![/green]")
            self.console.print(f"Commands processed: {stats['indexed_commands']}")
            self.console.print(f"Chunks created: {stats['total_chunks']}")
            if stats["failed_commands"] > 0:
                self.console.print(f"Failed: {stats['failed_commands']}", style="red")
            
        except Exception as e:
            self.console.print(f"Error during terminal history indexing: {e}", style="red")
        
        return stats
    
    def index_app_usage(self, hours_back: int = 24) -> Dict[str, Any]:
        """
        Index application usage data.
        
        Args:
            hours_back: Number of hours to look back
            
        Returns:
            Dictionary with indexing statistics
        """
        stats = {
            "total_apps": 0,
            "indexed_apps": 0,
            "failed_apps": 0,
            "total_chunks": 0
        }
        
        try:
            # Capture app usage data
            usage_data = self.app_usage_capture.get_app_usage_history(hours_back)
            stats["total_apps"] = len(usage_data)
            
            if not usage_data:
                self.console.print("No app usage data found.", style="yellow")
                return stats
            
            # Format for indexing
            documents = self.app_usage_capture.format_for_indexing(usage_data)
            
            # Index each document
            chunks_added = 0
            for doc in documents:
                try:
                    # Generate embedding
                    embedding = self._generate_embedding(doc["content"])
                    if not embedding:
                        stats["failed_apps"] += 1
                        continue
                    
                    # Generate unique ID
                    chunk_id = f"app_{hash(doc['metadata']['app_name'] + doc['metadata']['start_time'])}"
                    
                    # Check if already exists
                    if self._chunk_exists(chunk_id):
                        continue
                    
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[chunk_id],
                        embeddings=[embedding],
                        documents=[doc["content"]],
                        metadatas=[doc["metadata"]]
                    )
                    
                    chunks_added += 1
                    stats["indexed_apps"] += 1
                    
                except Exception as e:
                    self.console.print(f"Error indexing app usage: {e}", style="red")
                    stats["failed_apps"] += 1
            
            stats["total_chunks"] = chunks_added
            
            # Print summary
            self.console.print(f"\n[green]App usage indexing complete![/green]")
            self.console.print(f"Apps processed: {stats['indexed_apps']}")
            self.console.print(f"Chunks created: {stats['total_chunks']}")
            if stats["failed_apps"] > 0:
                self.console.print(f"Failed: {stats['failed_apps']}", style="red")
            
        except Exception as e:
            self.console.print(f"Error during app usage indexing: {e}", style="red")
        
        return stats
    
    def index_clipboard_history(self, hours_back: int = 24) -> Dict[str, Any]:
        """
        Index clipboard history.
        
        Args:
            hours_back: Number of hours to look back
            
        Returns:
            Dictionary with indexing statistics
        """
        stats = {
            "total_items": 0,
            "indexed_items": 0,
            "failed_items": 0,
            "total_chunks": 0
        }
        
        try:
            # Get clipboard history
            cutoff_time = datetime.now() - timedelta(hours=hours_back)
            recent_items = [
                item for item in self.clipboard_capture.clipboard_history
                if item.timestamp >= cutoff_time
            ]
            stats["total_items"] = len(recent_items)
            
            if not recent_items:
                self.console.print("No recent clipboard history found.", style="yellow")
                return stats
            
            # Format for indexing
            documents = self.clipboard_capture.format_for_indexing(recent_items)
            
            # Index each document
            chunks_added = 0
            for doc in documents:
                try:
                    # Generate embedding
                    embedding = self._generate_embedding(doc["content"])
                    if not embedding:
                        stats["failed_items"] += 1
                        continue
                    
                    # Generate unique ID
                    chunk_id = f"clipboard_{doc['metadata']['content_hash']}"
                    
                    # Check if already exists
                    if self._chunk_exists(chunk_id):
                        continue
                    
                    # Store in ChromaDB
                    self.collection.add(
                        ids=[chunk_id],
                        embeddings=[embedding],
                        documents=[doc["content"]],
                        metadatas=[doc["metadata"]]
                    )
                    
                    chunks_added += 1
                    stats["indexed_items"] += 1
                    
                except Exception as e:
                    self.console.print(f"Error indexing clipboard item: {e}", style="red")
                    stats["failed_items"] += 1
            
            stats["total_chunks"] = chunks_added
            
            # Print summary
            self.console.print(f"\n[green]Clipboard history indexing complete![/green]")
            self.console.print(f"Items processed: {stats['indexed_items']}")
            self.console.print(f"Chunks created: {stats['total_chunks']}")
            if stats["failed_items"] > 0:
                self.console.print(f"Failed: {stats['failed_items']}", style="red")
            
        except Exception as e:
            self.console.print(f"Error during clipboard history indexing: {e}", style="red")
        
        return stats
    
    def _get_files_to_index(self, directory: Path, recursive: bool) -> List[Path]:
        """Get list of files to index."""
        files = []
        
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"
        
        for file_path in directory.glob(pattern):
            if file_path.is_file() and self._should_index_file(file_path):
                files.append(file_path)
        return sorted(files)
    
    def _should_index_file(self, file_path: Path) -> bool:
        """Check if file should be indexed."""
        # Check extension
        if file_path.suffix.lower() not in self.config.supported_extensions:
            return False
        
        # Check for .brainignore
        ignore_file = file_path.parent / ".brainignore"
        if ignore_file.exists():
            with open(ignore_file, 'r') as f:
                ignore_patterns = [line.strip() for line in f if line.strip()]
                for pattern in ignore_patterns:
                    if pattern in str(file_path):
                        return False
        
        # Skip hidden files
        if file_path.name.startswith('.'):
            return False
        
        return True
    
    def _index_file(self, file_path: Path) -> int:
        """
        Index a single file.
        
        Returns:
            Number of chunks added
        """
        try:
            # Read file content
            content = self._read_file(file_path)
            if not content:
                return 0
            
            # Clean and chunk text
            clean_content = clean_text(content, file_path.suffix)
            chunks = chunk_text(
                clean_content, 
                self.config.chunk_size, 
                self.config.chunk_overlap
            )
            
            if not chunks:
                return 0
            
            # Generate embeddings and store
            chunks_added = 0
            for i, chunk in enumerate(chunks):
                chunk_id = self._generate_chunk_id(file_path, i)
                
                # Check if chunk already exists
                if self._chunk_exists(chunk_id):
                    continue
                
                # Generate embedding
                embedding = self._generate_embedding(chunk)
                if not embedding:
                    continue
                
                # Store in ChromaDB
                metadata = {
                    "file_path": str(file_path),
                    "file_name": file_path.name,
                    "file_type": get_file_type(file_path),
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "last_modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat(),
                    "file_size": file_path.stat().st_size
                }
                
                self.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[metadata]
                )
                
                chunks_added += 1
            
            return chunks_added
            
        except Exception as e:
            raise Exception(f"Error indexing {file_path}: {e}")
    
    def _read_file(self, file_path: Path) -> Optional[str]:
        """Read file content with proper encoding."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception:
                return None
        except Exception:
            return None
    
    def _generate_chunk_id(self, file_path: Path, chunk_index: int) -> str:
        """Generate unique ID for chunk."""
        content = f"{file_path}_{chunk_index}_{file_path.stat().st_mtime}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _chunk_exists(self, chunk_id: str) -> bool:
        """Check if chunk already exists in database."""
        try:
            result = self.collection.get(ids=[chunk_id])
            return len(result['ids']) > 0
        except Exception:
            return False
    
    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text using OpenAI API."""
        if not config_manager.get_api_key():
            self.console.print("Warning: No OpenAI API key found. Skipping embedding.", style="yellow")
            return None
        
        try:
            response = openai.embeddings.create(
                model=self.config.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            self.console.print(f"Error generating embedding: {e}", style="red")
            return None
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the indexed collection."""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection.name,
                "embedding_model": self.config.embedding_model
            }
        except Exception as e:
            return {"error": str(e)}
    
    def clear_index(self) -> bool:
        """Clear the entire index."""
        try:
            self.chroma_client.delete_collection("brain_memory")
            self.collection = self.chroma_client.create_collection(
                name="brain_memory",
                metadata={"description": "brAIn AI Memory Layer"}
            )
            return True
        except Exception as e:
            self.console.print(f"Error clearing index: {e}", style="red")
            return False
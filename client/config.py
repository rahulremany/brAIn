"""
Configuration management for brAIn - AI Memory Layer.
Handles paths, API keys, and database setup.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class BrainConfig:
    """Configuration for brAIn system."""
    
    # Paths
    data_dir: Path = Path.home() / ".brain"
    chroma_path: Path = data_dir / "brain_memory_v2"
    config_path: Path = data_dir / "config.json"
    
    # API Configuration
    openai_api_key: Optional[str] = None
    embedding_model: str = "text-embedding-3-large"
    llm_model: str = "gpt-4o"
    
    # Indexing Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    supported_extensions: tuple = (".py", ".md", ".txt", ".json", ".csv", ".yaml", ".yml")
    
    # Search Configuration
    default_top_k: int = 5
    similarity_threshold: float = -0.5


class ConfigManager:
    """Manages brAIn configuration and data directories."""
    
    def __init__(self):
        self.config = BrainConfig()
        self._ensure_directories()
        self._load_config()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist."""
        self.config.data_dir.mkdir(exist_ok=True)
        self.config.chroma_path.mkdir(exist_ok=True)
    
    def _load_config(self):
        """Load configuration from file or environment."""
        # Load from file if exists
        if self.config.config_path.exists():
            try:
                with open(self.config.config_path, 'r') as f:
                    saved_config = json.load(f)
                    self._update_config_from_dict(saved_config)
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")
        
        # Override with environment variables
        self.config.openai_api_key = os.getenv("OPENAI_API_KEY", self.config.openai_api_key)
        self.config.embedding_model = os.getenv("BRAIN_EMBEDDING_MODEL", self.config.embedding_model)
        self.config.llm_model = os.getenv("BRAIN_LLM_MODEL", self.config.llm_model)
    
    def _update_config_from_dict(self, config_dict: Dict[str, Any]):
        """Update config from dictionary."""
        for key, value in config_dict.items():
            if hasattr(self.config, key):
                if key in ["data_dir", "chroma_path", "config_path"]:
                    setattr(self.config, key, Path(value))
                else:
                    setattr(self.config, key, value)
    
    def save_config(self):
        """Save current configuration to file."""
        config_dict = {
            "data_dir": str(self.config.data_dir),
            "chroma_path": str(self.config.chroma_path),
            "embedding_model": self.config.embedding_model,
            "llm_model": self.config.llm_model,
            "chunk_size": self.config.chunk_size,
            "chunk_overlap": self.config.chunk_overlap,
            "default_top_k": self.config.default_top_k,
            "similarity_threshold": self.config.similarity_threshold,
        }
        
        try:
            with open(self.config.config_path, 'w') as f:
                json.dump(config_dict, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get_chroma_path(self) -> str:
        """Get ChromaDB path as string."""
        return str(self.config.chroma_path)
    
    def is_configured(self) -> bool:
        """Check if brAIn is properly configured."""
        return self.config.openai_api_key is not None
    
    def get_api_key(self) -> Optional[str]:
        """Get OpenAI API key."""
        return self.config.openai_api_key


# Global config instance
config_manager = ConfigManager()

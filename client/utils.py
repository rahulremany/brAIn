"""
Utility functions for brAIn file processing and text extraction.
"""

import os
import re
import mimetypes
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging


def detect_file_type(file_path: str) -> Tuple[str, str]:
    """
    Detect file type and MIME type.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Tuple of (file_type, mime_type)
    """
    file_ext = Path(file_path).suffix.lower()
    mime_type, _ = mimetypes.guess_type(file_path)
    
    # Map extensions to categories
    text_extensions = {
        '.txt', '.md', '.rst', '.py', '.js', '.ts', '.jsx', '.tsx',
        '.html', '.htm', '.css', '.scss', '.sass', '.less',
        '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
        '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat', '.cmd',
        '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hxx',
        '.java', '.scala', '.kt', '.go', '.rs', '.php', '.rb', '.pl',
        '.r', '.sql', '.dockerfile', '.gitignore', '.gitattributes',
        '.log', '.csv', '.tsv', '.properties'
    }
    
    binary_extensions = {
        '.pdf', '.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls'
    }
    
    if file_ext in text_extensions:
        return 'text', mime_type or 'text/plain'
    elif file_ext in binary_extensions:
        return 'binary', mime_type or 'application/octet-stream'
    else:
        return 'unknown', mime_type or 'application/octet-stream'


def clean_text(text: str) -> str:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text content
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove control characters except newlines and tabs
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Remove excessive blank lines
    text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
    
    return text.strip()


def extract_metadata_from_text(text: str, file_path: str) -> Dict[str, Any]:
    """
    Extract metadata from text content.
    
    Args:
        text: Text content
        file_path: Path to the file
        
    Returns:
        Dictionary with extracted metadata
    """
    metadata = {
        'word_count': len(text.split()),
        'char_count': len(text),
        'line_count': len(text.split('\n')),
        'language': detect_programming_language(file_path, text),
        'has_code': detect_code_patterns(text),
        'has_urls': bool(re.search(r'https?://\S+', text)),
        'has_emails': bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text))
    }
    
    return metadata


def detect_programming_language(file_path: str, text: str) -> Optional[str]:
    """
    Detect programming language from file extension and content.
    
    Args:
        file_path: Path to the file
        text: File content
        
    Returns:
        Detected language or None
    """
    file_ext = Path(file_path).suffix.lower()
    
    # Extension-based detection
    ext_map = {
        '.py': 'python',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.jsx': 'javascript',
        '.tsx': 'typescript',
        '.java': 'java',
        '.cpp': 'cpp',
        '.cc': 'cpp',
        '.cxx': 'cpp',
        '.c': 'c',
        '.h': 'c',
        '.hpp': 'cpp',
        '.go': 'go',
        '.rs': 'rust',
        '.php': 'php',
        '.rb': 'ruby',
        '.pl': 'perl',
        '.r': 'r',
        '.sql': 'sql',
        '.sh': 'bash',
        '.bash': 'bash',
        '.zsh': 'zsh',
        '.fish': 'fish',
        '.ps1': 'powershell',
        '.html': 'html',
        '.htm': 'html',
        '.css': 'css',
        '.scss': 'scss',
        '.sass': 'sass',
        '.json': 'json',
        '.xml': 'xml',
        '.yaml': 'yaml',
        '.yml': 'yaml',
        '.toml': 'toml',
        '.md': 'markdown',
        '.rst': 'restructuredtext'
    }
    
    if file_ext in ext_map:
        return ext_map[file_ext]
    
    # Content-based detection for files without clear extensions
    if not text:
        return None
    
    text_lower = text.lower()
    
    # Python patterns
    if any(pattern in text for pattern in ['def ', 'import ', 'from ', 'class ', '__init__']):
        return 'python'
    
    # JavaScript patterns
    if any(pattern in text for pattern in ['function ', 'var ', 'let ', 'const ', '=>']):
        return 'javascript'
    
    # Java patterns
    if any(pattern in text for pattern in ['public class', 'private ', 'public static void main']):
        return 'java'
    
    # C/C++ patterns
    if any(pattern in text for pattern in ['#include', 'int main(', 'printf(', 'cout <<']):
        return 'cpp' if 'cout' in text or 'std::' in text else 'c'
    
    return None


def detect_code_patterns(text: str) -> bool:
    """
    Detect if text contains code patterns.
    
    Args:
        text: Text content
        
    Returns:
        True if code patterns are detected
    """
    code_patterns = [
        r'\bdef\s+\w+\s*\(',  # Python function
        r'\bfunction\s+\w+\s*\(',  # JavaScript function
        r'\bclass\s+\w+',  # Class definition
        r'\bimport\s+\w+',  # Import statement
        r'\bfrom\s+\w+\s+import',  # Python import
        r'#include\s*<\w+>',  # C/C++ include
        r'\bpublic\s+class',  # Java class
        r'\bprivate\s+\w+',  # Private member
        r'\bpublic\s+\w+',  # Public member
        r'{\s*\n.*}',  # Code blocks
        r'\w+\s*=\s*function\s*\(',  # Function assignment
        r'console\.log\(',  # JavaScript console.log
        r'print\s*\(',  # Print statement
        r'if\s*\([^)]+\)\s*{',  # If statement with braces
        r'for\s*\([^)]+\)\s*{',  # For loop with braces
        r'while\s*\([^)]+\)\s*{',  # While loop with braces
    ]
    
    for pattern in code_patterns:
        if re.search(pattern, text, re.MULTILINE | re.IGNORECASE):
            return True
    
    return False


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def truncate_text(text: str, max_length: int = 200, suffix: str = "...") -> str:
    """
    Truncate text to specified length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, min_length: int = 3, max_keywords: int = 20) -> List[str]:
    """
    Extract keywords from text.
    
    Args:
        text: Text content
        min_length: Minimum keyword length
        max_keywords: Maximum number of keywords to return
        
    Returns:
        List of keywords
    """
    if not text:
        return []
    
    # Remove common stop words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
        'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him',
        'her', 'us', 'them', 'my', 'your', 'his', 'her', 'its', 'our', 'their'
    }
    
    # Extract words
    words = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', text.lower())
    
    # Filter words
    keywords = []
    word_counts = {}
    
    for word in words:
        if (len(word) >= min_length and 
            word not in stop_words and 
            not word.isdigit()):
            word_counts[word] = word_counts.get(word, 0) + 1
    
    # Sort by frequency and return top keywords
    sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
    keywords = [word for word, count in sorted_words[:max_keywords]]
    
    return keywords


def validate_file_path(file_path: str) -> bool:
    """
    Validate if file path exists and is readable.
    
    Args:
        file_path: Path to validate
        
    Returns:
        True if valid and readable
    """
    try:
        return os.path.exists(file_path) and os.path.isfile(file_path) and os.access(file_path, os.R_OK)
    except Exception:
        return False


def get_relative_path(file_path: str, base_path: str) -> str:
    """
    Get relative path from base path.
    
    Args:
        file_path: Absolute file path
        base_path: Base directory path
        
    Returns:
        Relative path
    """
    try:
        return os.path.relpath(file_path, base_path)
    except Exception:
        return file_path


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Setup logging configuration.
    
    Args:
        level: Logging level
        
    Returns:
        Configured logger
    """
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    return logging.getLogger(__name__)





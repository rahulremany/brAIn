"""
Text processing utilities for brAIn - AI Memory Layer.
Handles text cleaning, chunking, and file type detection.
"""

import re
from pathlib import Path
from typing import List, Dict, Any


def clean_text(text: str, file_extension: str) -> str:
    """
    Clean text content based on file type.
    
    Args:
        text: Raw text content
        file_extension: File extension (e.g., '.py', '.md')
    
    Returns:
        Cleaned text content
    """
    if file_extension == '.py':
        return _clean_python_code(text)
    elif file_extension in ['.md', '.txt']:
        return _clean_markdown_text(text)
    elif file_extension in ['.json', '.yaml', '.yml']:
        return _clean_structured_data(text)
    else:
        return _clean_generic_text(text)


def _clean_python_code(text: str) -> str:
    """Clean Python code by removing comments and docstrings."""
    lines = text.split('\n')
    cleaned_lines = []
    
    in_docstring = False
    docstring_quote = None
    
    for line in lines:
        # Handle docstrings
        if '"""' in line or "'''" in line:
            if not in_docstring:
                # Start of docstring
                if line.strip().startswith('"""') or line.strip().startswith("'''"):
                    docstring_quote = '"""' if '"""' in line else "'''"
                    in_docstring = True
                    # Keep the line if it's a single-line docstring
                    if line.count(docstring_quote) >= 2:
                        in_docstring = False
                continue
            else:
                # End of docstring
                if docstring_quote in line:
                    in_docstring = False
                continue
        
        if in_docstring:
            continue
        
        # Remove single-line comments
        if '#' in line:
            # Don't remove comments that are part of strings
            in_string = False
            quote_char = None
            comment_pos = -1
            
            for i, char in enumerate(line):
                if char in ['"', "'"] and (i == 0 or line[i-1] != '\\'):
                    if not in_string:
                        in_string = True
                        quote_char = char
                    elif char == quote_char:
                        in_string = False
                        quote_char = None
                elif char == '#' and not in_string:
                    comment_pos = i
                    break
            
            if comment_pos >= 0:
                line = line[:comment_pos]
        
        # Skip empty lines and whitespace-only lines
        if line.strip():
            cleaned_lines.append(line.strip())
    
    return '\n'.join(cleaned_lines)


def _clean_markdown_text(text: str) -> str:
    """Clean markdown text."""
    # Remove markdown headers but keep the text
    text = re.sub(r'^#+\s*', '', text, flags=re.MULTILINE)
    
    # Remove markdown links but keep the text
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    
    # Remove markdown bold/italic markers
    text = re.sub(r'\*\*([^\*]+)\*\*', r'\1', text)
    text = re.sub(r'\*([^\*]+)\*', r'\1', text)
    text = re.sub(r'__([^_]+)__', r'\1', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    
    # Remove code blocks but keep the content
    text = re.sub(r'```[^`]*```', '', text, flags=re.DOTALL)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    
    return text.strip()


def _clean_structured_data(text: str) -> str:
    """Clean structured data files (JSON, YAML)."""
    # For structured data, we want to keep the structure but clean whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith('#'):
            cleaned_lines.append(stripped)
    
    return '\n'.join(cleaned_lines)


def _clean_generic_text(text: str) -> str:
    """Clean generic text content."""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove common file headers/footers
    text = re.sub(r'^.*?Copyright.*?$', '', text, flags=re.MULTILINE | re.IGNORECASE)
    text = re.sub(r'^.*?License.*?$', '', text, flags=re.MULTILINE | re.IGNORECASE)
    
    return text.strip()


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum size of each chunk
        overlap: Number of characters to overlap between chunks
    
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text] if text.strip() else []
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at word boundary
        if end < len(text):
            # Look for the last space before the end
            last_space = text.rfind(' ', start, end)
            if last_space > start:
                end = last_space
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        # Move start position with overlap
        start = end - overlap
        if start >= len(text):
            break
    
    return chunks


def get_file_type(file_path: Path) -> str:
    """
    Get human-readable file type.
    
    Args:
        file_path: Path to file
    
    Returns:
        File type description
    """
    extension = file_path.suffix.lower()
    
    type_mapping = {
        '.py': 'Python',
        '.md': 'Markdown',
        '.txt': 'Text',
        '.json': 'JSON',
        '.yaml': 'YAML',
        '.yml': 'YAML',
        '.csv': 'CSV',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.html': 'HTML',
        '.css': 'CSS',
        '.sql': 'SQL',
        '.sh': 'Shell Script',
        '.bat': 'Batch Script',
        '.ps1': 'PowerShell',
        '.rb': 'Ruby',
        '.java': 'Java',
        '.cpp': 'C++',
        '.c': 'C',
        '.h': 'Header',
        '.go': 'Go',
        '.rs': 'Rust',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.kt': 'Kotlin',
        '.scala': 'Scala',
        '.r': 'R',
        '.m': 'MATLAB',
        '.jl': 'Julia',
        '.lua': 'Lua',
        '.pl': 'Perl',
        '.vim': 'Vim Script',
        '.dockerfile': 'Dockerfile',
        '.makefile': 'Makefile',
        '.cmake': 'CMake',
        '.gradle': 'Gradle',
        '.xml': 'XML',
        '.toml': 'TOML',
        '.ini': 'INI',
        '.cfg': 'Config',
        '.conf': 'Config',
        '.log': 'Log',
        '.gitignore': 'Git Ignore',
        '.env': 'Environment',
        '.dockerignore': 'Docker Ignore',
    }
    
    return type_mapping.get(extension, extension[1:].upper() if extension else 'Unknown')

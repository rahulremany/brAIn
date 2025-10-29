"""
Semantic search and retrieval for brAIn - AI Memory Layer.
Handles query processing, similarity search, and context assembly.
"""

import openai
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import chromadb
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .config import config_manager
from .unified_storage import UnifiedStorage


@dataclass
class SearchResult:
    """Result from semantic search."""
    content: str
    file_path: str
    file_name: str
    chunk_index: int
    similarity_score: float
    metadata: Dict[str, Any]


class BrainRetriever:
    """Semantic search and retrieval for brAIn memory layer."""
    
    def __init__(self):
        self.config = config_manager.config
        self.console = Console()
        
        # Initialize unified storage
        self.unified_storage = UnifiedStorage()
        
        # Initialize OpenAI client
        if config_manager.get_api_key():
            openai.api_key = config_manager.get_api_key()
    
    def search(self, query: str, top_k: int = None, min_score: float = None) -> List[SearchResult]:
        """
        Search for relevant content using semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of results to return
            min_score: Minimum similarity score threshold
        
        Returns:
            List of search results
        """
        # No need to check collection since we're using unified storage
        
        top_k = top_k or self.config.default_top_k
        min_score = min_score or self.config.similarity_threshold
        
        try:
            # Use unified storage search
            results = self.unified_storage.search(
                query=query,
                top_k=top_k
            )
            
            # Convert to SearchResult objects
            search_results = []
            for result in results:
                metadata = result['metadata']
                similarity_score = result['similarity']
                
                if similarity_score >= min_score:
                    # Handle different metadata structures
                    file_path = metadata.get('file_path', metadata.get('url', metadata.get('app_name', 'Unknown')))
                    file_name = metadata.get('file_name', metadata.get('title', metadata.get('command', 'Unknown')))
                    chunk_index = metadata.get('chunk_index', 0)
                    
                    search_results.append(SearchResult(
                        content=result['content'],
                        file_path=file_path,
                        file_name=file_name,
                        chunk_index=chunk_index,
                        similarity_score=similarity_score,
                        metadata=metadata
                    ))
            
            return search_results
            
        except Exception as e:
            self.console.print(f"Error during search: {e}", style="red")
            return []
    
    def ask(self, query: str, top_k: int = None) -> Tuple[str, List[SearchResult]]:
        """
        Ask a question and get an AI-generated answer with sources.
        
        Args:
            query: Question to ask
            top_k: Number of relevant chunks to use for context
        
        Returns:
            Tuple of (answer, sources)
        """
        if not config_manager.get_api_key():
            return "Error: No OpenAI API key configured. Set OPENAI_API_KEY environment variable.", []
        
        # Search for relevant content
        results = self.search(query, top_k=top_k or self.config.default_top_k)
        
        if not results:
            return "I couldn't find any relevant information in your indexed files.", []
        
        # Build context from search results
        context = self._build_context(results)
        
        # Generate answer using LLM
        answer = self._generate_answer(query, context, results)
        
        return answer, results
    
    def _build_context(self, results: List[SearchResult]) -> str:
        """Build context string from search results."""
        context_parts = []
        
        for i, result in enumerate(results, 1):
            chunk_num = int(result.chunk_index) + 1 if isinstance(result.chunk_index, (int, str)) and str(result.chunk_index).isdigit() else 1
            context_parts.append(
                f"[Source {i}] {result.file_name} (chunk {chunk_num}):\n"
                f"{result.content}\n"
            )
        
        return "\n".join(context_parts)
    
    def _generate_answer(self, query: str, context: str, sources: List[SearchResult]) -> str:
        """Generate answer using OpenAI API."""
        try:
            prompt = f"""You are brAIn, an AI memory layer that helps users find information from their local files.

User Question: {query}

Relevant Context from Local Files:
{context}

Instructions:
1. Answer the user's question based on the provided context
2. Be specific and cite the relevant files when possible
3. If the context doesn't contain enough information, say so
4. Keep your answer concise but helpful
5. Mention file names and locations when relevant

Answer:"""

            response = openai.chat.completions.create(
                model=self.config.llm_model,
                messages=[
                    {"role": "system", "content": "You are brAIn, a helpful AI assistant that answers questions based on local file content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating answer: {e}"
    
    def _generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text using OpenAI API."""
        if not config_manager.get_api_key():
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
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the indexed data."""
        if not self.collection:
            return {"error": "No collection found"}
        
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection.name,
                "embedding_model": self.config.embedding_model
            }
        except Exception as e:
            return {"error": str(e)}
    
    def display_answer(self, query: str, answer: str, sources: List[SearchResult]):
        """Display formatted answer with sources."""
        # Display the answer
        self.console.print(Panel(
            Text(answer, style="white"),
            title=f"brAIn Answer",
            border_style="blue"
        ))
        
        # Display sources
        if sources:
            self.console.print("\n[bold]Sources:[/bold]")
            for i, source in enumerate(sources, 1):
                self.console.print(
                    f"{i}. [cyan]{source.file_name}[/cyan] "
                    f"(chunk {source.chunk_index + 1}) "
                    f"[dim]- {source.similarity_score:.3f}[/dim]"
                )
                self.console.print(f"   [dim]{source.file_path}[/dim]")
                self.console.print()
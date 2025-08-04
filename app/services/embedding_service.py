from sentence_transformers import SentenceTransformer
from typing import List, Union
import numpy as np
from app.config import settings


class EmbeddingService:
    """Service for handling text embeddings using sentence-transformers."""
    
    def __init__(self):
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.dimension = settings.EMBEDDING_DIMENSION
    
    def embed_text(self, text: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
        """
        Embed text or list of texts into vectors.
        
        Args:
            text: Single text string or list of text strings
            
        Returns:
            List of floats (single embedding) or list of lists of floats (multiple embeddings)
        """
        if isinstance(text, str):
            # Single text
            embedding = self.model.encode(text, convert_to_tensor=False)
            return embedding.tolist()
        else:
            # List of texts
            embeddings = self.model.encode(text, convert_to_tensor=False)
            return embeddings.tolist()
    
    def embed_documents(self, documents: List[str]) -> List[List[float]]:
        """
        Embed a list of documents into vectors.
        
        Args:
            documents: List of document texts
            
        Returns:
            List of document embeddings
        """
        return self.embed_text(documents)
    
    def embed_query(self, query: str) -> List[float]:
        """
        Embed a single query into a vector.
        
        Args:
            query: Query text
            
        Returns:
            Query embedding
        """
        return self.embed_text(query)
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of the embeddings."""
        return self.dimension


# Global instance
embedding_service = EmbeddingService() 
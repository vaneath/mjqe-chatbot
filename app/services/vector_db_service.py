from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue
from typing import List, Dict, Optional, Tuple
import uuid
from app.config import settings
from app.services.embedding_service import embedding_service


class VectorDBService:
    """Service for handling Qdrant vector database operations."""
    
    def __init__(self):
        self.client = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self.dimension = embedding_service.get_embedding_dimension()
        self._ensure_collection_exists()
    
    def _ensure_collection_exists(self):
        """Ensure the collection exists, create if it doesn't."""
        collections = self.client.get_collections()
        collection_names = [col.name for col in collections.collections]
        
        if self.collection_name not in collection_names:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.dimension,
                    distance=Distance.COSINE
                )
            )
            print(f"Created collection: {self.collection_name}")
    
    def add_documents(self, documents: List[Dict[str, str]]) -> List[str]:
        """
        Add documents to the vector database.
        
        Args:
            documents: List of documents with 'text' and 'metadata' keys
            
        Returns:
            List of document IDs
        """
        if not documents:
            return []
        
        # Extract texts and create embeddings
        texts = [doc['text'] for doc in documents]
        embeddings = embedding_service.embed_documents(texts)
        
        # Create points for Qdrant
        points = []
        doc_ids = []
        
        for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
            doc_id = str(uuid.uuid4())
            doc_ids.append(doc_id)
            
            point = PointStruct(
                id=doc_id,
                vector=embedding,
                payload={
                    'text': doc['text'],
                    'metadata': doc.get('metadata', {}),
                    'source': doc.get('source', 'unknown'),
                    'chunk_index': doc.get('chunk_index', i)
                }
            )
            points.append(point)
        
        # Upsert points to Qdrant
        self.client.upsert(
            collection_name=self.collection_name,
            points=points
        )
        
        return doc_ids
    
    def search_similar(self, query: str, top_k: int = None, threshold: float = None) -> List[Dict]:
        """
        Search for similar documents based on query.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            threshold: Similarity threshold
            
        Returns:
            List of similar documents with scores
        """
        if top_k is None:
            top_k = settings.TOP_K_RESULTS
        if threshold is None:
            threshold = settings.SIMILARITY_THRESHOLD
        
        # Embed the query
        query_embedding = embedding_service.embed_query(query)
        
        # Search in Qdrant
        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k,
            score_threshold=threshold
        )
        
        # Format results
        results = []
        for result in search_result:
            results.append({
                'id': result.id,
                'text': result.payload['text'],
                'metadata': result.payload.get('metadata', {}),
                'source': result.payload.get('source', 'unknown'),
                'score': result.score
            })
        
        return results
    
    def delete_document(self, doc_id: str) -> bool:
        """
        Delete a document from the vector database.
        
        Args:
            doc_id: Document ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=[doc_id]
            )
            return True
        except Exception as e:
            print(f"Error deleting document {doc_id}: {e}")
            return False
    
    def get_collection_info(self) -> Dict:
        """Get information about the collection."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                'name': info.name,
                'vectors_count': info.vectors_count,
                'points_count': info.points_count,
                'status': info.status
            }
        except Exception as e:
            return {'error': str(e)}
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection."""
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="text",
                            match=MatchValue(value="")
                        )
                    ]
                )
            )
            return True
        except Exception as e:
            print(f"Error clearing collection: {e}")
            return False


# Global instance
vector_db_service = VectorDBService() 
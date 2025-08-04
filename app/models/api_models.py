from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class QueryRequest(BaseModel):
    """Request model for asking questions."""
    query: str = Field(..., description="The user's question", min_length=1, max_length=1000)
    top_k: Optional[int] = Field(5, description="Number of top results to retrieve", ge=1, le=20)
    threshold: Optional[float] = Field(0.7, description="Similarity threshold", ge=0.0, le=1.0)


class QueryResponse(BaseModel):
    """Response model for query answers."""
    answer: str = Field(..., description="Generated answer to the query")
    query: str = Field(..., description="Original query")
    context_docs: List[Dict] = Field(..., description="Retrieved context documents")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")


class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""
    message: str = Field(..., description="Upload status message")
    document_ids: List[str] = Field(..., description="IDs of uploaded document chunks")
    total_chunks: int = Field(..., description="Total number of chunks created")
    source: str = Field(..., description="Source document name")
    timestamp: datetime = Field(default_factory=datetime.now, description="Upload timestamp")


class TextUploadRequest(BaseModel):
    """Request model for uploading text content."""
    text: str = Field(..., description="Text content to process", min_length=1)
    source_name: Optional[str] = Field("text_input", description="Name for the text source")


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(default_factory=datetime.now, description="Health check timestamp")
    services: Dict[str, str] = Field(..., description="Status of individual services")
    version: str = Field(..., description="API version")


class CollectionInfoResponse(BaseModel):
    """Response model for collection information."""
    name: str = Field(..., description="Collection name")
    vectors_count: int = Field(..., description="Number of vectors in collection")
    points_count: int = Field(..., description="Number of points in collection")
    status: str = Field(..., description="Collection status")


class ErrorResponse(BaseModel):
    """Response model for errors."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")


class SearchResult(BaseModel):
    """Model for search results."""
    id: str = Field(..., description="Document ID")
    text: str = Field(..., description="Document text")
    metadata: Dict = Field(..., description="Document metadata")
    source: str = Field(..., description="Document source")
    score: float = Field(..., description="Similarity score")


class LLMStatusResponse(BaseModel):
    """Response model for LLM status check."""
    status: str = Field(..., description="Connection status")
    model: str = Field(..., description="Model name")
    available_models: Optional[List[str]] = Field(None, description="Available models")
    message: str = Field(..., description="Status message")
    error: Optional[str] = Field(None, description="Error details if any") 
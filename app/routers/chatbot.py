import time
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import JSONResponse
from typing import Optional
import os

from app.models.api_models import (
    QueryRequest, QueryResponse, DocumentUploadResponse, 
    TextUploadRequest, HealthResponse, CollectionInfoResponse,
    ErrorResponse, LLMStatusResponse
)
from app.services.embedding_service import embedding_service
from app.services.vector_db_service import vector_db_service
from app.services.llm_service import llm_service
from app.services.document_service import document_service
from app.config import settings


router = APIRouter(prefix="/api/v1", tags=["chatbot"])


@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """
    Ask a question and get an AI-generated answer based on the knowledge base.
    """
    start_time = time.time()
    
    try:
        # Search for relevant documents
        context_docs = vector_db_service.search_similar(
            query=request.query,
            top_k=request.top_k,
            threshold=request.threshold
        )

        print("vaneath context docs", context_docs)
        
        # Generate answer using LLM
        answer = llm_service.generate_answer(
            query=request.query,
            context_docs=context_docs
        )

        print("vaneath answer", answer)
        
        processing_time = time.time() - start_time
        
        return QueryResponse(
            answer=answer,
            query=request.query,
            context_docs=context_docs,
            processing_time=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@router.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    source_name: Optional[str] = Form(None)
):
    """
    Upload a document, process it, and add it to the knowledge base.
    """
    try:
        # Validate file
        if not document_service.validate_file(file.filename, file.size):
            raise HTTPException(
                status_code=400, 
                detail="Invalid file format or size. Supported formats: PDF, TXT, MD. Max size: 10MB"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Save file temporarily
        file_path = await document_service.save_uploaded_file(file_content, file.filename)
        
        try:
            # Process document
            documents = document_service.process_document(
                file_path=file_path,
                source_name=source_name or file.filename
            )
            
            if not documents:
                raise HTTPException(status_code=400, detail="No content extracted from document")
            
            # Add to vector database
            document_ids = vector_db_service.add_documents(documents)
            
            # Clean up temporary file
            os.remove(file_path)
            
            return DocumentUploadResponse(
                message="Document uploaded and processed successfully",
                document_ids=document_ids,
                total_chunks=len(documents),
                source=source_name or file.filename
            )
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(file_path):
                os.remove(file_path)
            raise e
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")


@router.post("/upload-text", response_model=DocumentUploadResponse)
async def upload_text(request: TextUploadRequest):
    """
    Upload text content and add it to the knowledge base.
    """
    try:
        # Process text content
        documents = document_service.process_text_content(
            text=request.text,
            source_name=request.source_name
        )
        
        if not documents:
            raise HTTPException(status_code=400, detail="No content to process")
        
        # Add to vector database
        document_ids = vector_db_service.add_documents(documents)
        
        return DocumentUploadResponse(
            message="Text content uploaded and processed successfully",
            document_ids=document_ids,
            total_chunks=len(documents),
            source=request.source_name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading text: {str(e)}")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Check the health status of all services.
    """
    try:
        services_status = {}
        
        # Check embedding service
        try:
            embedding_service.get_embedding_dimension()
            services_status["embedding_service"] = "healthy"
        except Exception as e:
            services_status["embedding_service"] = f"error: {str(e)}"
        
        # Check vector database
        try:
            vector_db_service.get_collection_info()
            services_status["vector_database"] = "healthy"
        except Exception as e:
            services_status["vector_database"] = f"error: {str(e)}"
        
        # Check LLM service
        try:
            llm_status = llm_service.test_connection()
            services_status["llm_service"] = llm_status["status"]
        except Exception as e:
            services_status["llm_service"] = f"error: {str(e)}"
        
        # Determine overall status
        overall_status = "healthy" if all(
            status == "healthy" or status.startswith("connected") 
            for status in services_status.values()
        ) else "degraded"
        
        return HealthResponse(
            status=overall_status,
            services=services_status,
            version=settings.API_VERSION
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/collection-info", response_model=CollectionInfoResponse)
async def get_collection_info():
    """
    Get information about the vector collection.
    """
    try:
        info = vector_db_service.get_collection_info()
        
        if "error" in info:
            raise HTTPException(status_code=500, detail=info["error"])
        
        return CollectionInfoResponse(**info)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting collection info: {str(e)}")


@router.get("/llm-status", response_model=LLMStatusResponse)
async def get_llm_status():
    """
    Check the status of the LLM service.
    """
    try:
        status = llm_service.test_connection()
        return LLMStatusResponse(**status)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error checking LLM status: {str(e)}")


@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a specific document from the knowledge base.
    """
    try:
        success = vector_db_service.delete_document(document_id)
        
        if success:
            return {"message": f"Document {document_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail=f"Document {document_id} not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")


@router.delete("/documents")
async def clear_knowledge_base():
    """
    Clear all documents from the knowledge base.
    """
    try:
        success = vector_db_service.clear_collection()
        
        if success:
            return {"message": "Knowledge base cleared successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear knowledge base")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing knowledge base: {str(e)}")


@router.get("/supported-formats")
async def get_supported_formats():
    """
    Get list of supported document formats.
    """
    return {
        "supported_formats": document_service.get_supported_formats(),
        "max_file_size_mb": settings.MAX_FILE_SIZE // (1024 * 1024)
    } 
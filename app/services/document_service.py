import os
import aiofiles
from typing import List, Dict
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
import markdown
from app.config import settings


class DocumentService:
    """Service for handling document processing, chunking, and text extraction."""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        # Ensure upload directory exists
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded file to the uploads directory.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            
        Returns:
            Path to saved file
        """
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        return file_path
    
    def process_document(self, file_path: str, source_name: str = None) -> List[Dict[str, str]]:
        """
        Process a document file and extract text chunks.
        
        Args:
            file_path: Path to the document file
            source_name: Name of the source document
            
        Returns:
            List of document chunks with text and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Extract text based on file type
        text = self._extract_text(file_path)
        
        if not text.strip():
            raise ValueError("No text content found in the document")
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Prepare documents for vector storage
        documents = []
        for i, chunk in enumerate(chunks):
            if chunk.strip():  # Skip empty chunks
                documents.append({
                    'text': chunk.strip(),
                    'metadata': {
                        'source': source_name or os.path.basename(file_path),
                        'chunk_index': i,
                        'file_path': file_path,
                        'total_chunks': len(chunks)
                    },
                    'source': source_name or os.path.basename(file_path),
                    'chunk_index': i
                })
        
        return documents
    
    def _extract_text(self, file_path: str) -> str:
        """
        Extract text from different file formats.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text content
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                return self._extract_pdf_text(file_path)
            elif file_extension == '.md':
                return self._extract_markdown_text(file_path)
            elif file_extension in ['.txt', '.md']:
                return self._extract_text_file(file_path)
            else:
                # Try to read as text file
                return self._extract_text_file(file_path)
                
        except Exception as e:
            raise ValueError(f"Error extracting text from {file_path}: {str(e)}")
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file."""
        loader = PyPDFLoader(file_path)
        pages = loader.load()
        return "\n".join([page.page_content for page in pages])
    
    def _extract_markdown_text(self, file_path: str) -> str:
        """Extract text from markdown file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
        
        # Convert markdown to plain text
        html = markdown.markdown(md_content)
        # Simple HTML to text conversion (remove HTML tags)
        import re
        text = re.sub(r'<[^>]+>', '', html)
        return text
    
    def _extract_text_file(self, file_path: str) -> str:
        """Extract text from plain text file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def process_text_content(self, text: str, source_name: str = "text_input") -> List[Dict[str, str]]:
        """
        Process raw text content and split into chunks.
        
        Args:
            text: Raw text content
            source_name: Name of the source
            
        Returns:
            List of document chunks
        """
        if not text.strip():
            return []
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Prepare documents for vector storage
        documents = []
        for i, chunk in enumerate(chunks):
            if chunk.strip():  # Skip empty chunks
                documents.append({
                    'text': chunk.strip(),
                    'metadata': {
                        'source': source_name,
                        'chunk_index': i,
                        'total_chunks': len(chunks)
                    },
                    'source': source_name,
                    'chunk_index': i
                })
        
        return documents
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats."""
        return ['.pdf', '.txt', '.md']
    
    def validate_file(self, filename: str, file_size: int) -> bool:
        """
        Validate uploaded file.
        
        Args:
            filename: Name of the file
            file_size: Size of the file in bytes
            
        Returns:
            True if file is valid, False otherwise
        """
        # Check file size
        if file_size > settings.MAX_FILE_SIZE:
            return False
        
        # Check file extension
        file_extension = os.path.splitext(filename)[1].lower()
        supported_formats = self.get_supported_formats()
        
        return file_extension in supported_formats


# Global instance
document_service = DocumentService() 
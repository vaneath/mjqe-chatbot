# Knowledge Chatbot API

A FastAPI-based RAG (Retrieval-Augmented Generation) chatbot API that allows users to ask questions based on organizational knowledge stored in a vector database.

## Features

- **RAG-based Question Answering**: Ask questions and get AI-generated answers based on uploaded documents
- **Document Upload**: Support for PDF, TXT, and Markdown files
- **Vector Search**: Efficient similarity search using Qdrant vector database
- **Local LLM Integration**: Uses Ollama for local LLM inference
- **Text Embedding**: Uses sentence-transformers for document and query embedding
- **RESTful API**: Clean API design with comprehensive documentation
- **Health Monitoring**: Built-in health checks for all services

## Architecture

```
User Query → FastAPI → Embedding → Vector Search → Context Retrieval → LLM → Answer
                ↓
            Document Upload → Text Extraction → Chunking → Embedding → Vector Storage
```

## Prerequisites

Before running this API, you need to have the following services running:

### 1. Qdrant Vector Database
```bash
# Using Docker
docker run -p 6333:6333 qdrant/qdrant

# Or install locally
# Follow instructions at: https://qdrant.tech/documentation/guides/installation/
```

### 2. Ollama LLM Service
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull and run a model (e.g., llama2)
ollama pull llama2
ollama run llama2
```

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd mjqe-chatbot
```

2. **Create a virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp env.example .env
# Edit .env with your configuration
```

5. **Create uploads directory**
```bash
mkdir uploads
```

## Configuration

The API can be configured using environment variables or a `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `QDRANT_HOST` | Qdrant server host | `localhost` |
| `QDRANT_PORT` | Qdrant server port | `6333` |
| `QDRANT_COLLECTION_NAME` | Vector collection name | `knowledge_base` |
| `OLLAMA_BASE_URL` | Ollama API URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | LLM model name | `llama2` |
| `EMBEDDING_MODEL` | Embedding model | `all-MiniLM-L6-v2` |
| `EMBEDDING_DIMENSION` | Embedding dimension | `384` |
| `TOP_K_RESULTS` | Number of search results | `5` |
| `SIMILARITY_THRESHOLD` | Similarity threshold | `0.7` |
| `UPLOAD_DIR` | Upload directory | `uploads` |
| `MAX_FILE_SIZE` | Max file size in bytes | `10485760` (10MB) |

## Running the API

### Development
```bash
python main.py
```

### Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Core Endpoints

#### `POST /api/v1/ask`
Ask a question and get an AI-generated answer.

**Request:**
```json
{
  "query": "What is the company's refund policy?",
  "top_k": 5,
  "threshold": 0.7
}
```

**Response:**
```json
{
  "answer": "Based on the company policy document...",
  "query": "What is the company's refund policy?",
  "context_docs": [...],
  "timestamp": "2024-01-01T12:00:00",
  "processing_time": 1.23
}
```

#### `POST /api/v1/upload-document`
Upload a document to the knowledge base.

**Request:** Multipart form data with file and optional `source_name`

**Response:**
```json
{
  "message": "Document uploaded and processed successfully",
  "document_ids": ["uuid1", "uuid2"],
  "total_chunks": 2,
  "source": "policy.pdf",
  "timestamp": "2024-01-01T12:00:00"
}
```

#### `POST /api/v1/upload-text`
Upload text content to the knowledge base.

**Request:**
```json
{
  "text": "Your text content here...",
  "source_name": "manual_entry"
}
```

### Management Endpoints

#### `GET /api/v1/health`
Check the health status of all services.

#### `GET /api/v1/collection-info`
Get information about the vector collection.

#### `GET /api/v1/llm-status`
Check the status of the LLM service.

#### `DELETE /api/v1/documents/{document_id}`
Delete a specific document.

#### `DELETE /api/v1/documents`
Clear all documents from the knowledge base.

#### `GET /api/v1/supported-formats`
Get list of supported document formats.

## Usage Examples

### Using curl

1. **Upload a document:**
```bash
curl -X POST "http://localhost:8000/api/v1/upload-document" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@policy.pdf" \
  -F "source_name=company_policy"
```

2. **Ask a question:**
```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the refund policy?",
    "top_k": 3
  }'
```

3. **Check health:**
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

### Using Python

```python
import requests

# Upload document
with open('policy.pdf', 'rb') as f:
    files = {'file': f}
    data = {'source_name': 'company_policy'}
    response = requests.post('http://localhost:8000/api/v1/upload-document', 
                           files=files, data=data)
    print(response.json())

# Ask question
response = requests.post('http://localhost:8000/api/v1/ask', 
                        json={'query': 'What is the refund policy?'})
print(response.json()['answer'])
```

## Development

### Project Structure
```
mjqe-chatbot/
├── app/
│   ├── __init__.py
│   ├── config.py              # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── api_models.py      # Pydantic models
│   ├── routers/
│   │   ├── __init__.py
│   │   └── chatbot.py         # API endpoints
│   └── services/
│       ├── __init__.py
│       ├── embedding_service.py    # Text embedding
│       ├── vector_db_service.py    # Vector database operations
│       ├── llm_service.py          # LLM integration
│       └── document_service.py     # Document processing
├── uploads/                   # Uploaded files
├── main.py                    # FastAPI application
├── requirements.txt           # Python dependencies
├── env.example               # Environment variables example
└── README.md                 # This file
```

### Adding New Features

1. **New Service**: Add to `app/services/`
2. **New Endpoints**: Add to `app/routers/`
3. **New Models**: Add to `app/models/`
4. **Configuration**: Add to `app/config.py`

## Troubleshooting

### Common Issues

1. **Qdrant Connection Error**
   - Ensure Qdrant is running on the configured host/port
   - Check firewall settings

2. **Ollama Connection Error**
   - Ensure Ollama is running: `ollama serve`
   - Verify model is available: `ollama list`

3. **Embedding Model Download**
   - First run may take time to download the embedding model
   - Check internet connection

4. **File Upload Issues**
   - Verify file format is supported
   - Check file size limits
   - Ensure uploads directory exists

### Logs

Check the console output for detailed error messages and processing information.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License. 
# Jarvis - Personal AI Assistant

A self-hosted AI assistant that uses local LLMs and vector databases to answer questions about your documents.

## Features

- Natural language query understanding
- Document upload (PDF, TXT, DOCX)
- Context-aware responses using RAG (Retrieval-Augmented Generation)
- Conversation memory
- Self-hosted (no cloud APIs required)
- Uses local LLM via Ollama

## Prerequisites

1. **Python 3.8+**
2. **Node.js 16+**
3. **Ollama** installed and running with a model (e.g., `mistral`, `llama2`)
4. **Pinecone account** with API key (free tier available)

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Jarvis
```

### 2. Backend Setup

#### Install Python Dependencies
```bash
cd backend
pip install -r ../requirements.txt
```

#### Configure Environment Variables
Copy the `.env` file and update with your values:
```bash
# Copy the template
cp .env.example .env
```

Update the `.env` file with your values:
- `PINECONE_API_KEY`: Your Pinecone API key
- `PINECONE_ENVIRONMENT`: Your Pinecone environment (e.g., gcp-starter)
- `PINECONE_INDEX_NAME`: Index name (e.g., jarvis-documents)
- `OLLAMA_MODEL`: Model name (e.g., mistral, llama2)

#### Start the Backend Server
```bash
cd backend
python main.py
```

The backend will start on `http://localhost:8000`

### 3. Frontend Setup

#### Install Node Dependencies
```bash
cd frontend
npm install
```

#### Start the Frontend Server
```bash
npm run dev
```

The frontend will start on `http://localhost:3000` and automatically open in your browser.

### 4. Running Ollama

Make sure Ollama is running and has a model pulled:

```bash
# Start Ollama (if not already running)
ollama serve

# Pull a model (if not already pulled)
ollama pull mistral
```

## Usage

1. Upload documents using the upload button (PDF, TXT, DOCX supported)
2. Ask questions about your documents in the chat interface
3. The AI will search through your documents and provide context-aware answers

## API Endpoints

- `GET /` - Root endpoint
- `POST /chat` - Chat endpoint for queries
- `POST /upload` - Upload documents
- `GET /health` - Health check

## Architecture

```
Frontend (React) ↔ Backend (FastAPI) ↔ Ollama (Local LLM) ↔ Pinecone (Vector DB)
```

### Components

- **Frontend**: React app with chat interface
- **Backend**: FastAPI server handling requests
- **LLM Module**: Interfaces with local Ollama models
- **Embeddings**: Generates vector embeddings for text
- **VectorDB**: Manages Pinecone vector storage
- **RAG Pipeline**: Handles retrieval-augmented generation
- **Utils**: Document processing utilities

## Troubleshooting

1. **Ollama not responding**: Make sure `ollama serve` is running
2. **Pinecone connection errors**: Check your API key and environment settings
3. **Document upload fails**: Ensure file format is supported (PDF, TXT, DOCX)
4. **Slow responses**: May be due to local hardware limitations

## Customization

- Change LLM model in `.env` file
- Adjust embedding dimensions in vector database setup
- Modify system prompt in `llm_client.py`
- Adjust chunk size in `file_processor.py`

## Security Note

- Keep your Pinecone API key secure
- In production, restrict CORS origins in `main.py`
- Use HTTPS for production deployments
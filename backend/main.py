from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv
from typing import List, Optional
import logging

from schemas.chat import ChatRequest, ChatResponse
from rag.pipeline import RAGPipeline
from utils.file_processor import process_document
from vectordb.pinecone_manager import PineconeManager

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Jarvis - Personal AI Assistant",
    description="A self-hosted AI assistant using local LLM and vector database",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG Pipeline
rag_pipeline = RAGPipeline()
pinecone_manager = PineconeManager()

class UploadResponse(BaseModel):
    message: str
    chunks_count: int

@app.get("/")
async def root():
    return {"message": "Welcome to Jarvis - Your Personal AI Assistant"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_request: ChatRequest):
    """
    Main chat endpoint that processes user queries using RAG
    """
    try:
        response = await rag_pipeline.process_query(
            query=chat_request.message,
            session_id=chat_request.session_id
        )
        return ChatResponse(response=response)
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process documents for RAG
    """
    try:
        # Check if file type is supported
        if not file.filename.lower().endswith(('.txt', '.pdf')):
            raise HTTPException(
                status_code=400, 
                detail="Only PDF and TXT files are supported"
            )
        
        # Process the document
        chunks = await process_document(file)
        
        # Store embeddings in Pinecone
        await pinecone_manager.store_embeddings(chunks, file.filename)
        
        return UploadResponse(
            message=f"Successfully processed {file.filename}",
            chunks_count=len(chunks)
        )
    except Exception as e:
        logger.error(f"Error processing document upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "jarvis-backend"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True
    )
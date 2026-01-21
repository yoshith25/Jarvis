import pinecone
from typing import List, Dict, Any
import logging
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()

logger = logging.getLogger(__name__)

class PineconeManager:
    """
    Manager class for Pinecone vector database operations
    """
    
    def __init__(self):
        # Initialize Pinecone
        api_key = os.getenv("PINECONE_API_KEY")
        environment = os.getenv("PINECONE_ENVIRONMENT", "gcp-starter")
        index_name = os.getenv("PINECONE_INDEX_NAME", "jarvis-documents")
        
        if not api_key:
            raise ValueError("PINECONE_API_KEY environment variable is required")
        
        pinecone.init(api_key=api_key, environment=environment)
        self.index_name = index_name
        
        # Create index if it doesn't exist
        if index_name not in pinecone.list_indexes():
            pinecone.create_index(
                name=index_name,
                dimension=384,  # Dimension of all-MiniLM-L6-v2 embeddings
                metric='cosine'
            )
        
        self.index = pinecone.Index(index_name)
        logger.info(f"Connected to Pinecone index: {index_name}")
    
    async def store_embeddings(self, chunks: List[Dict], filename: str):
        """
        Store document chunks with embeddings in Pinecone
        """
        try:
            # Prepare vectors for upsert
            vectors = []
            for i, chunk in enumerate(chunks):
                vector_id = f"{filename}_{i}"
                embedding = chunk['embedding']
                
                metadata = {
                    'text': chunk['text'],
                    'source': filename,
                    'chunk_id': i
                }
                
                vectors.append((vector_id, embedding, metadata))
            
            # Upsert vectors to Pinecone in batches
            batch_size = 100
            for i in range(0, len(vectors), batch_size):
                batch = vectors[i:i+batch_size]
                self.index.upsert(vectors=batch)
                
            logger.info(f"Stored {len(vectors)} vectors for file: {filename}")
        except Exception as e:
            logger.error(f"Error storing embeddings in Pinecone: {str(e)}")
            raise
    
    async def query_similar(self, query_embedding: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query Pinecone for similar documents
        """
        try:
            # Query Pinecone for similar vectors
            response = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            # Extract relevant information from response
            results = []
            for match in response['matches']:
                results.append({
                    'text': match['metadata']['text'],
                    'source': match['metadata']['source'],
                    'score': match['score']
                })
            
            logger.info(f"Found {len(results)} similar documents")
            return results
            
        except Exception as e:
            logger.error(f"Error querying Pinecone: {str(e)}")
            raise
from typing import List, Dict, Any
import logging
from embeddings.generator import EmbeddingGenerator
from vectordb.pinecone_manager import PineconeManager
from llm.llm_client import LLMClient

logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    Main RAG (Retrieval-Augmented Generation) pipeline
    Handles the complete flow from query to response
    """
    
    def __init__(self):
        self.embedding_generator = EmbeddingGenerator()
        self.pinecone_manager = PineconeManager()
        self.llm_client = LLMClient()
        self.conversation_history = {}  # In-memory storage for session history
        
        logger.info("Initialized RAG Pipeline")
    
    async def process_query(self, query: str, session_id: str = None) -> str:
        """
        Process a user query through the RAG pipeline
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embedding_generator.generate_embedding(query)
            
            # Retrieve relevant context from Pinecone
            relevant_docs = await self.pinecone_manager.query_similar(
                query_embedding=query_embedding,
                top_k=5
            )
            
            # Build context from retrieved documents
            context = self._build_context(relevant_docs)
            
            # Get conversation history if session ID is provided
            conversation_context = ""
            if session_id:
                conversation_context = self._get_conversation_history(session_id)
            
            # Combine all context
            full_context = f"{conversation_context}\n\nRelevant Documents:\n{context}".strip()
            
            # Generate response using LLM
            response = await self.llm_client.generate_response(
                prompt=query,
                context=full_context
            )
            
            # Store conversation history if session ID is provided
            if session_id:
                self._store_conversation_history(session_id, query, response)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {str(e)}")
            return "Sorry, I encountered an error processing your request. Please try again."
    
    def _build_context(self, relevant_docs: List[Dict[str, Any]]) -> str:
        """
        Build context string from relevant documents
        """
        if not relevant_docs:
            return "No relevant documents found in the knowledge base."
        
        context_parts = []
        for doc in relevant_docs:
            context_parts.append(f"Source: {doc['source']}\nContent: {doc['text']}\n")
        
        return "\n".join(context_parts)
    
    def _get_conversation_history(self, session_id: str) -> str:
        """
        Get conversation history for a session
        """
        history = self.conversation_history.get(session_id, [])
        history_str = ""
        for entry in history[-5:]:  # Get last 5 exchanges
            history_str += f"User: {entry['user']}\nAssistant: {entry['assistant']}\n\n"
        return history_str.strip()
    
    def _store_conversation_history(self, session_id: str, user_message: str, assistant_response: str):
        """
        Store conversation history for a session
        """
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        self.conversation_history[session_id].append({
            'user': user_message,
            'assistant': assistant_response
        })
        
        # Limit history to last 10 exchanges to prevent memory issues
        if len(self.conversation_history[session_id]) > 10:
            self.conversation_history[session_id] = self.conversation_history[session_id][-10:]
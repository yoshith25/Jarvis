import ollama
import asyncio
from typing import Dict, Any, List
import logging
from dotenv import load_dotenv
import os

load_dotenv()

logger = logging.getLogger(__name__)

class LLMClient:
    """
    Client for interacting with local LLM via Ollama
    """
    
    def __init__(self):
        self.model = os.getenv("OLLAMA_MODEL", "mistral")
        logger.info(f"Initialized LLM client with model: {self.model}")
    
    async def generate_response(self, prompt: str, context: str = "") -> str:
        """
        Generate response from LLM with context
        """
        try:
            # Construct the system prompt with context
            system_prompt = f"""You are Jarvis, a helpful AI assistant. 
            Your purpose is to assist users by providing accurate and helpful responses.
            When answering questions, prioritize information from the provided context.
            If the answer is not available in the provided context, clearly state: 
            "Information not available in provided data".
            
            Context: {context}"""
            
            # Prepare the message for the LLM
            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ]
            
            # Generate response using Ollama
            response = await asyncio.to_thread(
                ollama.chat,
                model=self.model,
                messages=messages
            )
            
            return response['message']['content']
            
        except Exception as e:
            logger.error(f"Error generating response from LLM: {str(e)}")
            raise
    
    async def embed_text(self, text: str) -> List[float]:
        """
        Generate embeddings for text using Ollama
        """
        try:
            response = await asyncio.to_thread(
                ollama.embeddings,
                model=self.model,
                prompt=text
            )
            return response['embedding']
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
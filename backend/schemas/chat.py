from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    """
    Schema for chat request
    """
    message: str
    session_id: Optional[str] = None  # For conversation memory

class ChatResponse(BaseModel):
    """
    Schema for chat response
    """
    response: str
    session_id: Optional[str] = None
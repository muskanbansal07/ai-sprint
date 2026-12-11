"""Request and response shapes for the chat API."""
from pydantic import BaseModel, Field, ConfigDict

MAX_MESSAGE_CHARS = 4000


class ChatRequest(BaseModel):
    """Request Model"""
    model_config = ConfigDict(str_strip_whitespace=True)
    session_id: str = Field(
        min_length=1, 
        max_length=64
    )
    message: str = Field(
        min_length=1, 
        max_length=MAX_MESSAGE_CHARS
    )


class ChatResponse(BaseModel):
    """Response Model"""
    reply: str
    session_id: str
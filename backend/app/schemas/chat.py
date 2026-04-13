"""
Chat schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class MessageRole(str, Enum):
    """Message roles in chat."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class ChatSessionBase(BaseModel):
    """Base chat session schema."""
    title: Optional[str] = None


class ChatSessionCreate(ChatSessionBase):
    """Schema for chat session creation."""
    pass


class ChatSessionUpdate(BaseModel):
    """Schema for chat session updates."""
    title: Optional[str] = None


class ChatSessionResponse(ChatSessionBase):
    """Schema for chat session response."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    """Base chat message schema."""
    role: MessageRole
    content: str


class ChatMessageCreate(ChatMessageBase):
    """Schema for chat message creation."""
    tool_calls: Optional[str] = None
    tool_call_id: Optional[str] = None


class ChatMessageResponse(ChatMessageBase):
    """Schema for chat message response."""
    id: int
    session_id: int
    tool_calls: Optional[str]
    tool_call_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatSessionDetailResponse(ChatSessionResponse):
    """Schema for chat session with messages."""
    messages: List[ChatMessageResponse] = []


class ChatRequest(BaseModel):
    """Schema for chat request."""
    message: str = Field(..., min_length=1)
    session_id: Optional[int] = None


class ChatResponse(BaseModel):
    """Schema for chat response."""
    message: ChatMessageResponse
    session: ChatSessionResponse
    actions: List[Dict[str, Any]] = []


class AgentAction(BaseModel):
    """Schema for agent action."""
    action_type: str
    parameters: Dict[str, Any]

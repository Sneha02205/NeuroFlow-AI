"""
Chat models for AI chat interface.
"""
from sqlalchemy import Column, String, Text, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from app.db.base_model import BaseModel


class MessageRole(str, enum.Enum):
    """Message roles in chat."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class ChatSession(BaseModel):
    """Chat session for grouping messages."""
    __tablename__ = "chat_sessions"
    
    title = Column(String(255), nullable=True)
    
    # Foreign Keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at")


class ChatMessage(BaseModel):
    """Individual chat message."""
    __tablename__ = "chat_messages"
    
    role = Column(SQLEnum(MessageRole), nullable=False)
    content = Column(Text, nullable=False)
    
    # For tool calls
    tool_calls = Column(Text, nullable=True)  # JSON string of tool calls
    tool_call_id = Column(String(100), nullable=True)  # ID for tool responses
    
    # Foreign Keys
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")

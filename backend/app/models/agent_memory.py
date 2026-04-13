"""
Agent memory model for storing AI agent context.
"""
from sqlalchemy import Column, String, Text, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.base_model import BaseModel


class AgentMemory(BaseModel):
    """Store AI agent memories and context."""
    __tablename__ = "agent_memories"
    
    # Memory type: "conversation", "preference", "task_context", etc.
    memory_type = Column(String(50), nullable=False)
    
    # Key for quick lookup
    memory_key = Column(String(255), nullable=True)
    
    # The actual memory content
    content = Column(Text, nullable=False)
    
    # Additional metadata
    meta_data = Column(JSON, default=dict)
    
    # Foreign Keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="agent_memories")

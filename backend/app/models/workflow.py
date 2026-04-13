"""
Workflow model for the workflow builder.
"""
from sqlalchemy import Column, String, Text, Integer, ForeignKey, Boolean, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from app.db.base_model import BaseModel


class WorkflowStatus(str, enum.Enum):
    """Workflow status options."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"


class Workflow(BaseModel):
    """Workflow model for workflow builder."""
    __tablename__ = "workflows"
    
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(WorkflowStatus), default=WorkflowStatus.DRAFT)
    is_active = Column(Boolean, default=False)
    
    # Workflow structure stored as JSON
    nodes = Column(JSON, default=list)  # List of workflow nodes
    edges = Column(JSON, default=list)  # Connections between nodes
    
    # Trigger configuration
    trigger_type = Column(String(50), nullable=True)  # "schedule", "webhook", "event"
    trigger_config = Column(JSON, default=dict)
    
    # Foreign Keys
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationships
    owner = relationship("User", back_populates="workflows")
    executions = relationship("WorkflowExecution", back_populates="workflow", cascade="all, delete-orphan")

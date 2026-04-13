"""
Workflow execution model for tracking workflow runs.
"""
from sqlalchemy import Column, String, Text, Integer, ForeignKey, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.base_model import BaseModel


class ExecutionStatus(str, enum.Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowExecution(BaseModel):
    """Track workflow execution history."""
    __tablename__ = "workflow_executions"
    
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=False)
    status = Column(SQLEnum(ExecutionStatus), default=ExecutionStatus.PENDING)
    
    # Execution details
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Input/output data
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    
    # Execution logs
    logs = Column(JSON, default=list)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="executions")

"""
Workflow schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class WorkflowStatus(str, Enum):
    """Workflow status options."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"


class NodeType(str, Enum):
    """Workflow node types."""
    TRIGGER = "trigger"
    AI_AGENT = "ai_agent"
    ACTION = "action"
    CONDITION = "condition"
    DELAY = "delay"
    WEBHOOK = "webhook"
    EMAIL = "email"
    NOTIFICATION = "notification"


class WorkflowNode(BaseModel):
    """Workflow node definition."""
    id: str
    type: NodeType
    position: Dict[str, float]  # {x, y}
    data: Dict[str, Any]  # Node-specific configuration


class WorkflowEdge(BaseModel):
    """Workflow edge/connection definition."""
    id: str
    source: str
    target: str
    sourceHandle: Optional[str] = None
    targetHandle: Optional[str] = None


class WorkflowBase(BaseModel):
    """Base workflow schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: WorkflowStatus = WorkflowStatus.DRAFT
    is_active: bool = False


class WorkflowCreate(WorkflowBase):
    """Schema for workflow creation."""
    nodes: List[WorkflowNode] = []
    edges: List[WorkflowEdge] = []
    trigger_type: Optional[str] = None
    trigger_config: Dict[str, Any] = {}


class WorkflowUpdate(BaseModel):
    """Schema for workflow updates."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[WorkflowStatus] = None
    is_active: Optional[bool] = None
    nodes: Optional[List[WorkflowNode]] = None
    edges: Optional[List[WorkflowEdge]] = None
    trigger_type: Optional[str] = None
    trigger_config: Optional[Dict[str, Any]] = None


class WorkflowResponse(WorkflowBase):
    """Schema for workflow response."""
    id: int
    owner_id: int
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]
    trigger_type: Optional[str]
    trigger_config: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WorkflowListResponse(BaseModel):
    """Schema for paginated workflow list."""
    total: int
    items: list[WorkflowResponse]


# Execution schemas

class ExecutionStatus(str, Enum):
    """Workflow execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class WorkflowExecutionResponse(BaseModel):
    """Schema for workflow execution response."""
    id: int
    workflow_id: int
    status: ExecutionStatus
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    logs: list[Dict[str, Any]]
    created_at: datetime
    
    class Config:
        from_attributes = True

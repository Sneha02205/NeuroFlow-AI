"""
Workflow service for business logic.
"""
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
import json

from app.models.workflow import Workflow, WorkflowStatus
from app.models.execution import WorkflowExecution, ExecutionStatus
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate


class WorkflowService:
    """Service for workflow-related operations."""
    
    @staticmethod
    def get_by_id(db: Session, workflow_id: int, owner_id: int) -> Optional[Workflow]:
        """Get workflow by ID and owner."""
        return db.query(Workflow).filter(
            Workflow.id == workflow_id,
            Workflow.owner_id == owner_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session, 
        owner_id: int,
        status: Optional[WorkflowStatus] = None,
        skip: int = 0, 
        limit: int = 100
    ) -> tuple[List[Workflow], int]:
        """Get all workflows for a user with optional filtering."""
        query = db.query(Workflow).filter(Workflow.owner_id == owner_id)
        
        if status:
            query = query.filter(Workflow.status == status)
        
        total = query.count()
        workflows = query.order_by(Workflow.created_at.desc()).offset(skip).limit(limit).all()
        
        return workflows, total
    
    @staticmethod
    def create(db: Session, workflow_data: WorkflowCreate, owner_id: int) -> Workflow:
        """Create new workflow."""
        db_workflow = Workflow(
            name=workflow_data.name,
            description=workflow_data.description,
            status=workflow_data.status,
            is_active=workflow_data.is_active,
            nodes=[node.dict() for node in workflow_data.nodes],
            edges=[edge.dict() for edge in workflow_data.edges],
            trigger_type=workflow_data.trigger_type,
            trigger_config=workflow_data.trigger_config,
            owner_id=owner_id
        )
        
        db.add(db_workflow)
        db.commit()
        db.refresh(db_workflow)
        
        return db_workflow
    
    @staticmethod
    def update(db: Session, workflow: Workflow, workflow_data: WorkflowUpdate) -> Workflow:
        """Update workflow."""
        update_data = workflow_data.dict(exclude_unset=True)
        
        # Convert Pydantic models to dicts for JSON fields
        if "nodes" in update_data and update_data["nodes"]:
            update_data["nodes"] = [node.dict() for node in update_data["nodes"]]
        
        if "edges" in update_data and update_data["edges"]:
            update_data["edges"] = [edge.dict() for edge in update_data["edges"]]
        
        for field, value in update_data.items():
            setattr(workflow, field, value)
        
        db.commit()
        db.refresh(workflow)
        
        return workflow
    
    @staticmethod
    def delete(db: Session, workflow: Workflow) -> None:
        """Delete workflow."""
        db.delete(workflow)
        db.commit()
    
    @staticmethod
    def toggle_active(db: Session, workflow: Workflow) -> Workflow:
        """Toggle workflow active status."""
        workflow.is_active = not workflow.is_active
        
        if workflow.is_active:
            workflow.status = WorkflowStatus.ACTIVE
        else:
            workflow.status = WorkflowStatus.PAUSED
        
        db.commit()
        db.refresh(workflow)
        
        return workflow


class WorkflowExecutionService:
    """Service for workflow execution tracking."""
    
    @staticmethod
    def create_execution(
        db: Session, 
        workflow_id: int, 
        input_data: dict
    ) -> WorkflowExecution:
        """Create new workflow execution record."""
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            status=ExecutionStatus.PENDING,
            input_data=input_data,
            logs=[]
        )
        
        db.add(execution)
        db.commit()
        db.refresh(execution)
        
        return execution
    
    @staticmethod
    def start_execution(db: Session, execution: WorkflowExecution) -> None:
        """Mark execution as started."""
        execution.status = ExecutionStatus.RUNNING
        execution.started_at = datetime.utcnow()
        db.commit()
    
    @staticmethod
    def complete_execution(
        db: Session, 
        execution: WorkflowExecution, 
        output_data: dict,
        success: bool = True
    ) -> None:
        """Mark execution as completed."""
        execution.status = ExecutionStatus.SUCCESS if success else ExecutionStatus.FAILED
        execution.completed_at = datetime.utcnow()
        execution.output_data = output_data
        db.commit()
    
    @staticmethod
    def add_log(db: Session, execution: WorkflowExecution, message: str, level: str = "info") -> None:
        """Add log entry to execution."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "message": message
        }
        
        logs = execution.logs or []
        logs.append(log_entry)
        execution.logs = logs
        
        db.commit()
    
    @staticmethod
    def get_executions(
        db: Session, 
        workflow_id: int,
        skip: int = 0, 
        limit: int = 50
    ) -> tuple[List[WorkflowExecution], int]:
        """Get execution history for a workflow."""
        query = db.query(WorkflowExecution).filter(
            WorkflowExecution.workflow_id == workflow_id
        )
        
        total = query.count()
        executions = query.order_by(
            WorkflowExecution.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return executions, total


workflow_service = WorkflowService()
workflow_execution_service = WorkflowExecutionService()

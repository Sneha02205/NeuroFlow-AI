"""
Workflow builder and automation API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List
import asyncio

from app.db.database import get_db
from app.api.auth import get_current_active_user
from app.models.user import User
from app.models.workflow import WorkflowStatus
from app.schemas.workflow import (
    WorkflowCreate, WorkflowUpdate, WorkflowResponse, WorkflowListResponse,
    WorkflowExecutionResponse
)
from app.services.workflow_service import workflow_service, workflow_execution_service
from app.services.automation_engine import automation_engine

router = APIRouter(prefix="/workflows", tags=["Workflows"])


@router.get("", response_model=WorkflowListResponse)
def list_workflows(
    status: Optional[WorkflowStatus] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all workflows for the current user."""
    workflows, total = workflow_service.get_all(
        db, current_user.id, status=status, skip=skip, limit=limit
    )
    
    return WorkflowListResponse(total=total, items=workflows)


@router.post("", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
def create_workflow(
    workflow_data: WorkflowCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new workflow."""
    workflow = workflow_service.create(db, workflow_data, current_user.id)
    return workflow


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(
    workflow_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific workflow by ID."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(
    workflow_id: int,
    workflow_data: WorkflowUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a workflow."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    updated_workflow = workflow_service.update(db, workflow, workflow_data)
    return updated_workflow


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(
    workflow_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a workflow."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    workflow_service.delete(db, workflow)
    return None


@router.post("/{workflow_id}/toggle", response_model=WorkflowResponse)
def toggle_workflow(
    workflow_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Toggle workflow active status."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    updated_workflow = workflow_service.toggle_active(db, workflow)
    return updated_workflow


@router.post("/{workflow_id}/execute", response_model=WorkflowExecutionResponse)
async def execute_workflow(
    workflow_id: int,
    background_tasks: BackgroundTasks,
    trigger_data: Optional[dict] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Execute a workflow manually."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    # Execute workflow
    execution = await automation_engine.execute_workflow(db, workflow, trigger_data or {})
    
    return execution


@router.get("/{workflow_id}/executions", response_model=List[WorkflowExecutionResponse])
def get_workflow_executions(
    workflow_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get execution history for a workflow."""
    workflow = workflow_service.get_by_id(db, workflow_id, current_user.id)
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    executions, _ = workflow_execution_service.get_executions(db, workflow_id, skip, limit)
    return executions

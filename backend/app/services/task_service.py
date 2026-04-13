"""
Task service for business logic.
"""
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List

from app.models.task import Task, TaskPriority, TaskStatus
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    """Service for task-related operations."""
    
    @staticmethod
    def get_by_id(db: Session, task_id: int, owner_id: int) -> Optional[Task]:
        """Get task by ID and owner."""
        return db.query(Task).filter(
            Task.id == task_id,
            Task.owner_id == owner_id
        ).first()
    
    @staticmethod
    def get_all(
        db: Session, 
        owner_id: int, 
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        skip: int = 0, 
        limit: int = 100
    ) -> tuple[List[Task], int]:
        """Get all tasks for a user with optional filtering."""
        query = db.query(Task).filter(Task.owner_id == owner_id)
        
        if status:
            query = query.filter(Task.status == status)
        
        if priority:
            query = query.filter(Task.priority == priority)
        
        total = query.count()
        tasks = query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()
        
        return tasks, total
    
    @staticmethod
    def create(db: Session, task_data: TaskCreate, owner_id: int) -> Task:
        """Create new task."""
        db_task = Task(
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority,
            status=task_data.status,
            deadline=task_data.deadline,
            owner_id=owner_id
        )
        
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        return db_task
    
    @staticmethod
    def update(db: Session, task: Task, task_data: TaskUpdate) -> Task:
        """Update task."""
        update_data = task_data.dict(exclude_unset=True)
        
        # Check if status is changing to completed
        if "status" in update_data and update_data["status"] == TaskStatus.COMPLETED:
            update_data["completed_at"] = datetime.utcnow()
        
        for field, value in update_data.items():
            setattr(task, field, value)
        
        db.commit()
        db.refresh(task)
        
        return task
    
    @staticmethod
    def delete(db: Session, task: Task) -> None:
        """Delete task."""
        db.delete(task)
        db.commit()
    
    @staticmethod
    def get_upcoming_deadlines(db: Session, owner_id: int, days: int = 7) -> List[Task]:
        """Get tasks with upcoming deadlines."""
        from datetime import timedelta
        
        deadline_threshold = datetime.utcnow() + timedelta(days=days)
        
        return db.query(Task).filter(
            Task.owner_id == owner_id,
            Task.status != TaskStatus.COMPLETED,
            Task.deadline <= deadline_threshold
        ).order_by(Task.deadline).all()


task_service = TaskService()

"""
Seed data script for populating the database with sample data.
"""
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.db.database import SessionLocal, engine
from app.db.base_model import BaseModel
from app.models import User, Task, Workflow, ChatSession
from app.models.task import TaskPriority, TaskStatus
from app.models.workflow import WorkflowStatus
from app.core.security import get_password_hash


def create_sample_user(db: Session) -> User:
    """Create a sample user."""
    user = db.query(User).filter(User.email == "demo@example.com").first()
    if user:
        print("Sample user already exists, skipping...")
        return user
    
    user = User(
        email="demo@example.com",
        username="demo_user",
        hashed_password=get_password_hash("demo123"),
        full_name="Demo User",
        is_active=True,
        is_superuser=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"Created user: {user.username} ({user.email})")
    return user


def create_sample_tasks(db: Session, user: User):
    """Create sample tasks for the user."""
    existing_count = db.query(Task).filter(Task.owner_id == user.id).count()
    if existing_count > 0:
        print("Sample tasks already exist, skipping...")
        return
    
    tasks = [
        Task(
            title="Review Q1 project proposals",
            description="Go through all project proposals and provide feedback",
            priority=TaskPriority.HIGH,
            status=TaskStatus.IN_PROGRESS,
            deadline=datetime.utcnow() + timedelta(days=3),
            owner_id=user.id
        ),
        Task(
            title="Prepare weekly team meeting",
            description="Create agenda and prepare slides",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.PENDING,
            deadline=datetime.utcnow() + timedelta(days=1),
            owner_id=user.id
        ),
        Task(
            title="Update documentation",
            description="Review and update API documentation",
            priority=TaskPriority.LOW,
            status=TaskStatus.PENDING,
            deadline=None,
            owner_id=user.id
        ),
        Task(
            title="Fix critical bug in production",
            description="Investigate and resolve the authentication issue",
            priority=TaskPriority.URGENT,
            status=TaskStatus.IN_PROGRESS,
            deadline=datetime.utcnow() + timedelta(hours=4),
            owner_id=user.id
        ),
        Task(
            title="Complete monthly report",
            description="Compile all metrics and create summary",
            priority=TaskPriority.HIGH,
            status=TaskStatus.COMPLETED,
            deadline=datetime.utcnow() - timedelta(days=2),
            completed_at=datetime.utcnow() - timedelta(days=1),
            owner_id=user.id
        )
    ]
    
    for task in tasks:
        db.add(task)
    
    db.commit()
    print(f"Created {len(tasks)} sample tasks")


def create_sample_workflows(db: Session, user: User):
    """Create sample workflows for the user."""
    existing_count = db.query(Workflow).filter(Workflow.owner_id == user.id).count()
    if existing_count > 0:
        print("Sample workflows already exist, skipping...")
        return
    
    workflows = [
        Workflow(
            name="Daily Task Summary",
            description="Send a summary of pending tasks every morning",
            status=WorkflowStatus.ACTIVE,
            is_active=True,
            trigger_type="schedule",
            trigger_config={"schedule": "0 9 * * *"},  # 9 AM daily
            nodes=[
                {
                    "id": "trigger-1",
                    "type": "trigger",
                    "position": {"x": 100, "y": 100},
                    "data": {"label": "9 AM Daily", "triggerType": "schedule"}
                },
                {
                    "id": "ai-1",
                    "type": "ai_agent",
                    "position": {"x": 100, "y": 200},
                    "data": {"label": "Summarize Tasks", "prompt": "Get pending tasks and create a summary"}
                },
                {
                    "id": "action-1",
                    "type": "action",
                    "position": {"x": 100, "y": 300},
                    "data": {"label": "Send Email", "actionType": "send_email"}
                }
            ],
            edges=[
                {"id": "e1", "source": "trigger-1", "target": "ai-1"},
                {"id": "e2", "source": "ai-1", "target": "action-1"}
            ],
            owner_id=user.id
        ),
        Workflow(
            name="High Priority Alert",
            description="Send notification when high priority task is created",
            status=WorkflowStatus.DRAFT,
            is_active=False,
            trigger_type="event",
            trigger_config={"event": "task.created", "condition": "priority == 'high'"},
            nodes=[
                {
                    "id": "trigger-1",
                    "type": "trigger",
                    "position": {"x": 100, "y": 100},
                    "data": {"label": "High Priority Task Created", "triggerType": "event"}
                },
                {
                    "id": "action-1",
                    "type": "action",
                    "position": {"x": 100, "y": 200},
                    "data": {"label": "Send Notification", "actionType": "send_notification"}
                }
            ],
            edges=[
                {"id": "e1", "source": "trigger-1", "target": "action-1"}
            ],
            owner_id=user.id
        ),
        Workflow(
            name="Deadline Reminder",
            description="Remind about upcoming deadlines",
            status=WorkflowStatus.ACTIVE,
            is_active=True,
            trigger_type="schedule",
            trigger_config={"schedule": "0 17 * * *"},  # 5 PM daily
            nodes=[
                {
                    "id": "trigger-1",
                    "type": "trigger",
                    "position": {"x": 100, "y": 100},
                    "data": {"label": "5 PM Daily", "triggerType": "schedule"}
                },
                {
                    "id": "ai-1",
                    "type": "ai_agent",
                    "position": {"x": 100, "y": 200},
                    "data": {"label": "Check Deadlines", "prompt": "Find tasks due within 24 hours"}
                },
                {
                    "id": "action-1",
                    "type": "action",
                    "position": {"x": 100, "y": 300},
                    "data": {"label": "Send Reminder", "actionType": "send_notification"}
                }
            ],
            edges=[
                {"id": "e1", "source": "trigger-1", "target": "ai-1"},
                {"id": "e2", "source": "ai-1", "target": "action-1"}
            ],
            owner_id=user.id
        )
    ]
    
    for workflow in workflows:
        db.add(workflow)
    
    db.commit()
    print(f"Created {len(workflows)} sample workflows")


def create_sample_chat_sessions(db: Session, user: User):
    """Create sample chat sessions for the user."""
    existing_count = db.query(ChatSession).filter(ChatSession.user_id == user.id).count()
    if existing_count > 0:
        print("Sample chat sessions already exist, skipping...")
        return
    
    from app.models.chat import ChatMessage, MessageRole
    
    # Create a sample chat session
    session = ChatSession(
        title="Getting Started Help",
        user_id=user.id
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    
    # Add messages
    messages = [
        ChatMessage(
            session_id=session.id,
            role=MessageRole.USER,
            content="How do I create a workflow?"
        ),
        ChatMessage(
            session_id=session.id,
            role=MessageRole.ASSISTANT,
            content="I can help you create workflows! Here are the steps:\n\n1. Go to the Workflow Builder page\n2. Click 'Create Workflow'\n3. Add nodes: Start with a Trigger, then add Actions or AI Agents\n4. Connect the nodes to define the flow\n5. Configure each node's settings\n6. Save and activate your workflow\n\nWould you like me to create a sample workflow for you?"
        )
    ]
    
    for msg in messages:
        db.add(msg)
    
    db.commit()
    print(f"Created sample chat session with {len(messages)} messages")


def seed_database():
    """Main function to seed the database."""
    print("=" * 50)
    print("Seeding Database")
    print("=" * 50)
    
    db = SessionLocal()
    try:
        # Create sample user
        user = create_sample_user(db)
        
        # Create sample data
        create_sample_tasks(db, user)
        create_sample_workflows(db, user)
        create_sample_chat_sessions(db, user)
        
        print("=" * 50)
        print("Database seeding completed successfully!")
        print("=" * 50)
        print("\nYou can log in with:")
        print("  Email: demo@example.com")
        print("  Password: demo123")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

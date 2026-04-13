"""
Chat and AI agent API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.db.database import get_db
from app.api.auth import get_current_active_user
from app.models.user import User
from app.schemas.chat import (
    ChatSessionCreate, ChatSessionUpdate, ChatSessionResponse, 
    ChatSessionDetailResponse, ChatMessageResponse, ChatRequest, ChatResponse,
    ChatMessageCreate, MessageRole
)
from app.services.chat_service import chat_service
from app.services.ai_agent_service import ai_agent_service

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.get("/sessions", response_model=List[ChatSessionResponse])
def list_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all chat sessions for the current user."""
    sessions, _ = chat_service.get_all_sessions(db, current_user.id, skip=skip, limit=limit)
    return sessions


@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
def create_session(
    session_data: ChatSessionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new chat session."""
    session = chat_service.create_session(db, session_data, current_user.id)
    return session


@router.get("/sessions/{session_id}", response_model=ChatSessionDetailResponse)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific chat session with messages."""
    session = chat_service.get_session_by_id(db, session_id, current_user.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    messages = chat_service.get_messages(db, session_id)
    
    return ChatSessionDetailResponse(
        id=session.id,
        user_id=session.user_id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=messages
    )


@router.put("/sessions/{session_id}", response_model=ChatSessionResponse)
def update_session(
    session_id: int,
    session_data: ChatSessionUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a chat session."""
    session = chat_service.get_session_by_id(db, session_id, current_user.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    updated_session = chat_service.update_session(db, session, session_data)
    return updated_session


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a chat session."""
    session = chat_service.get_session_by_id(db, session_id, current_user.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    chat_service.delete_session(db, session)
    return None


@router.post("/send", response_model=ChatResponse)
async def send_message(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Send a message to the AI agent and get a response."""
    # Get or create session
    if chat_request.session_id:
        session = chat_service.get_session_by_id(db, chat_request.session_id, current_user.id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
    else:
        # Create new session
        session_data = ChatSessionCreate(title=f"Chat {chat_request.message[:30]}...")
        session = chat_service.create_session(db, session_data, current_user.id)
    
    # Save user message
    user_message_data = ChatMessageCreate(
        role=MessageRole.USER,
        content=chat_request.message
    )
    user_message = chat_service.add_message(db, session.id, user_message_data)
    
    # Process with AI agent
    ai_response = await ai_agent_service.process_message(
        db, current_user.id, session.id, chat_request.message
    )
    
    # Save AI response
    ai_message_data = ChatMessageCreate(
        role=MessageRole.ASSISTANT,
        content=ai_response["content"]
    )
    ai_message = chat_service.add_message(db, session.id, ai_message_data)
    
    # Execute any actions suggested by AI
    action_results = []
    for action in ai_response.get("actions", []):
        result = await ai_agent_service.execute_action(
            db,
            current_user.id,
            action["action_type"],
            action["parameters"]
        )
        action_results.append({
            "action": action,
            "result": result
        })
    
    # Update session title if it's the first message
    if not session.title or session.title.startswith("Chat "):
        title = chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message
        session_data = ChatSessionUpdate(title=title)
        session = chat_service.update_session(db, session, session_data)
    
    return ChatResponse(
        message=ai_message,
        session=session,
        actions=action_results
    )


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
def get_messages(
    session_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get messages for a chat session."""
    session = chat_service.get_session_by_id(db, session_id, current_user.id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    messages = chat_service.get_messages(db, session_id, skip=skip, limit=limit)
    return messages

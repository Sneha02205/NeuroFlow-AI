"""
Chat service for managing chat sessions and messages.
"""
from sqlalchemy.orm import Session
from typing import Optional, List

from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.schemas.chat import ChatSessionCreate, ChatSessionUpdate, ChatMessageCreate


class ChatService:
    """Service for chat-related operations."""
    
    @staticmethod
    def get_session_by_id(db: Session, session_id: int, user_id: int) -> Optional[ChatSession]:
        """Get chat session by ID and user."""
        return db.query(ChatSession).filter(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id
        ).first()
    
    @staticmethod
    def get_all_sessions(
        db: Session, 
        user_id: int,
        skip: int = 0, 
        limit: int = 100
    ) -> tuple[List[ChatSession], int]:
        """Get all chat sessions for a user."""
        query = db.query(ChatSession).filter(ChatSession.user_id == user_id)
        
        total = query.count()
        sessions = query.order_by(ChatSession.updated_at.desc()).offset(skip).limit(limit).all()
        
        return sessions, total
    
    @staticmethod
    def create_session(db: Session, session_data: ChatSessionCreate, user_id: int) -> ChatSession:
        """Create new chat session."""
        db_session = ChatSession(
            title=session_data.title,
            user_id=user_id
        )
        
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        
        return db_session
    
    @staticmethod
    def update_session(
        db: Session, 
        session: ChatSession, 
        session_data: ChatSessionUpdate
    ) -> ChatSession:
        """Update chat session."""
        update_data = session_data.dict(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(session, field, value)
        
        db.commit()
        db.refresh(session)
        
        return session
    
    @staticmethod
    def delete_session(db: Session, session: ChatSession) -> None:
        """Delete chat session."""
        db.delete(session)
        db.commit()
    
    @staticmethod
    def add_message(
        db: Session, 
        session_id: int, 
        message_data: ChatMessageCreate
    ) -> ChatMessage:
        """Add message to chat session."""
        db_message = ChatMessage(
            session_id=session_id,
            role=message_data.role,
            content=message_data.content,
            tool_calls=message_data.tool_calls,
            tool_call_id=message_data.tool_call_id
        )
        
        db.add(db_message)
        db.commit()
        db.refresh(db_message)
        
        return db_message
    
    @staticmethod
    def get_messages(db: Session, session_id: int, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        """Get messages for a chat session."""
        return db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(
            ChatMessage.created_at
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_recent_messages(
        db: Session, 
        session_id: int, 
        limit: int = 10
    ) -> List[ChatMessage]:
        """Get recent messages for context."""
        return db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(
            ChatMessage.created_at.desc()
        ).limit(limit).all()[::-1]  # Reverse to get chronological order


chat_service = ChatService()

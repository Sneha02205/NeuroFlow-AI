"""
AI Agent service for processing natural language and tool calling.
"""
import json
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from datetime import datetime
import openai

from app.core.config import get_settings
from app.models.agent_memory import AgentMemory
from app.services.chat_service import chat_service
from app.schemas.chat import ChatMessageCreate, MessageRole

settings = get_settings()

# Initialize OpenAI client
openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

# Available tools for the agent
AGENT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title of the task"
                    },
                    "description": {
                        "type": "string",
                        "description": "Detailed description of the task"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "urgent"],
                        "description": "Priority level of the task"
                    },
                    "deadline": {
                        "type": "string",
                        "description": "Deadline in YYYY-MM-DD format (optional)"
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_tasks",
            "description": "Get the user's tasks, optionally filtered by status",
            "parameters": {
                "type": "object",
                "properties": {
                    "status": {
                        "type": "string",
                        "enum": ["pending", "in_progress", "completed"],
                        "description": "Filter by task status"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of tasks to return"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_workflow",
            "description": "Create a new workflow automation",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of the workflow"
                    },
                    "description": {
                        "type": "string",
                        "description": "Description of what the workflow does"
                    },
                    "trigger_type": {
                        "type": "string",
                        "enum": ["schedule", "event", "webhook"],
                        "description": "How the workflow is triggered"
                    }
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "City name or location"
                    }
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plan_day",
            "description": "Create a plan for the day based on tasks and priorities",
            "parameters": {
                "type": "object",
                "properties": {
                    "focus_areas": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Specific areas to focus on today"
                    }
                }
            }
        }
    }
]


class AgentMemoryService:
    """Service for managing agent memory."""
    
    @staticmethod
    def store_memory(
        db: Session, 
        user_id: int, 
        memory_type: str, 
        content: str,
        memory_key: Optional[str] = None,
        metadata: Dict[str, Any] = None
    ) -> AgentMemory:
        """Store a memory for the agent."""
        memory = AgentMemory(
            user_id=user_id,
            memory_type=memory_type,
            memory_key=memory_key,
            content=content,
            meta_data=metadata or {}
        )
        
        db.add(memory)
        db.commit()
        db.refresh(memory)
        
        return memory
    
    @staticmethod
    def get_memories(
        db: Session, 
        user_id: int, 
        memory_type: Optional[str] = None,
        limit: int = 10
    ) -> List[AgentMemory]:
        """Retrieve memories for context."""
        query = db.query(AgentMemory).filter(AgentMemory.user_id == user_id)
        
        if memory_type:
            query = query.filter(AgentMemory.memory_type == memory_type)
        
        return query.order_by(AgentMemory.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_preference(db: Session, user_id: int, key: str) -> Optional[str]:
        """Get a user preference."""
        memory = db.query(AgentMemory).filter(
            AgentMemory.user_id == user_id,
            AgentMemory.memory_type == "preference",
            AgentMemory.memory_key == key
        ).first()
        
        return memory.content if memory else None


class AIAgentService:
    """Service for AI agent operations."""
    
    def __init__(self):
        self.memory_service = AgentMemoryService()
    
    def _build_system_prompt(self, user_id: int, db: Session) -> str:
        """Build system prompt with context."""
        # Get user preferences
        work_hours = self.memory_service.get_preference(db, user_id, "work_hours") or "9 AM - 5 PM"
        timezone = self.memory_service.get_preference(db, user_id, "timezone") or "UTC"
        
        return f"""You are an AI Workflow Automation Assistant. You help users manage tasks, create workflows, and automate their work.

Your capabilities:
1. Create and manage tasks with priorities and deadlines
2. Build workflow automations for repetitive tasks
3. Retrieve weather information
4. Plan users' days based on their tasks

User context:
- Work hours: {work_hours}
- Timezone: {timezone}

When creating workflows, suggest practical automations like:
- Morning task summaries
- Deadline reminders
- Daily planning routines

Be helpful, proactive, and ask clarifying questions when needed."""
    
    def _build_messages(
        self, 
        user_message: str, 
        session_messages: List[Any],
        system_prompt: str
    ) -> List[Dict[str, str]]:
        """Build message list for OpenAI API."""
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add recent conversation history
        for msg in session_messages:
            role = "user" if msg.role == MessageRole.USER else "assistant"
            messages.append({"role": role, "content": msg.content})
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        return messages
    
    async def process_message(
        self,
        db: Session,
        user_id: int,
        session_id: int,
        message: str
    ) -> Dict[str, Any]:
        """Process user message with AI agent loop."""
        
        # Check if OpenAI client is configured
        if not openai_client or not settings.OPENAI_API_KEY:
            return {
                "content": "AI service is not configured. Please set the OPENAI_API_KEY environment variable.",
                "actions": []
            }
        
        try:
            # Get recent messages for context
            recent_messages = chat_service.get_recent_messages(db, session_id, limit=10)
            
            # Build system prompt with user context
            system_prompt = self._build_system_prompt(user_id, db)
            
            # Build message list
            messages = self._build_messages(message, recent_messages, system_prompt)
            
            # Step 1: Initial planning phase
            response = openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                tools=AGENT_TOOLS,
                tool_choice="auto",
                temperature=0.7,
                max_tokens=1000
            )
            
            assistant_message = response.choices[0].message
            
            # Process tool calls if any
            actions = []
            if assistant_message.tool_calls:
                for tool_call in assistant_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    actions.append({
                        "action_type": function_name,
                        "parameters": function_args
                    })
                
                # Add tool results to conversation and get final response
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content or "",
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": tc.type,
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in assistant_message.tool_calls
                    ]
                })
                
                # Add tool results (empty for now - will be filled by executor)
                for tool_call in assistant_message.tool_calls:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps({"status": "pending", "message": "Action queued for execution"})
                    })
                
                # Get final response
                final_response = openai_client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=1000
                )
                
                final_message = final_response.choices[0].message
                content = final_message.content
            else:
                content = assistant_message.content
            
            return {
                "content": content,
                "actions": actions
            }
            
        except Exception as e:
            return {
                "content": f"I encountered an error processing your request: {str(e)}",
                "actions": []
            }
    
    async def execute_action(
        self,
        db: Session,
        user_id: int,
        action_type: str,
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a tool/action."""
        from app.services.task_service import task_service
        from app.services.workflow_service import workflow_service
        from app.schemas.task import TaskCreate
        from app.schemas.workflow import WorkflowCreate
        
        result = {"status": "success", "data": None}
        
        try:
            if action_type == "create_task":
                from datetime import datetime
                deadline = None
                if parameters.get("deadline"):
                    try:
                        deadline = datetime.strptime(parameters["deadline"], "%Y-%m-%d")
                    except ValueError:
                        pass
                
                task_data = TaskCreate(
                    title=parameters["title"],
                    description=parameters.get("description", ""),
                    priority=parameters.get("priority", "medium"),
                    deadline=deadline
                )
                task = task_service.create(db, task_data, user_id)
                result["data"] = {"task_id": task.id, "title": task.title}
                
            elif action_type == "get_tasks":
                from app.models.task import TaskStatus
                status = None
                if parameters.get("status"):
                    try:
                        status = TaskStatus(parameters["status"])
                    except ValueError:
                        pass
                
                tasks, _ = task_service.get_all(
                    db, 
                    user_id, 
                    status=status, 
                    limit=parameters.get("limit", 10)
                )
                result["data"] = [
                    {"id": t.id, "title": t.title, "status": t.status.value, "priority": t.priority.value}
                    for t in tasks
                ]
                
            elif action_type == "create_workflow":
                workflow_data = WorkflowCreate(
                    name=parameters["name"],
                    description=parameters.get("description", ""),
                    trigger_type=parameters.get("trigger_type"),
                    nodes=[],
                    edges=[]
                )
                workflow = workflow_service.create(db, workflow_data, user_id)
                result["data"] = {"workflow_id": workflow.id, "name": workflow.name}
                
            elif action_type == "get_weather":
                # Mock weather service
                location = parameters.get("location", "Unknown")
                result["data"] = {
                    "location": location,
                    "temperature": "72°F",
                    "condition": "Partly Cloudy",
                    "humidity": "65%",
                    "note": "This is mock weather data. Integrate with a real weather API for production."
                }
                
            elif action_type == "plan_day":
                # Get user's tasks
                tasks, _ = task_service.get_all(db, user_id, limit=20)
                pending_tasks = [t for t in tasks if t.status.value in ["pending", "in_progress"]]
                
                # Sort by priority and deadline
                priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
                pending_tasks.sort(key=lambda t: (priority_order.get(t.priority.value, 2), t.deadline or datetime.max))
                
                focus_areas = parameters.get("focus_areas", [])
                
                result["data"] = {
                    "total_tasks": len(pending_tasks),
                    "scheduled_tasks": [
                        {"id": t.id, "title": t.title, "priority": t.priority.value}
                        for t in pending_tasks[:5]  # Top 5 priority tasks
                    ],
                    "focus_areas": focus_areas,
                    "suggestions": [
                        "Start with high priority tasks",
                        "Take breaks every 90 minutes",
                        "Review and update task statuses"
                    ]
                }
                
        except Exception as e:
            result = {"status": "error", "error": str(e)}
        
        return result


ai_agent_service = AIAgentService()
agent_memory_service = AgentMemoryService()

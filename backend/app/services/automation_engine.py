"""
Automation engine for executing workflows.
"""
import asyncio
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any, List
import json

from app.models.workflow import Workflow, WorkflowStatus
from app.models.execution import WorkflowExecution, ExecutionStatus
from app.services.workflow_service import workflow_execution_service
from app.services.task_service import task_service
from app.schemas.task import TaskCreate


class WorkflowNodeExecutor:
    """Executor for individual workflow nodes."""
    
    @staticmethod
    async def execute_trigger(node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute trigger node - validates trigger conditions."""
        return {
            "status": "success",
            "output": {"triggered": True, "timestamp": datetime.utcnow().isoformat()}
        }
    
    @staticmethod
    async def execute_ai_agent(node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute AI agent node - processes with AI."""
        config = node.get("data", {})
        prompt = config.get("prompt", "")
        
        # In production, this would call the AI service
        # For now, simulate AI processing
        return {
            "status": "success",
            "output": {
                "processed": True,
                "result": f"AI processed: {prompt}",
                "confidence": 0.95
            }
        }
    
    @staticmethod
    async def execute_action(node: Dict[str, Any], context: Dict[str, Any], db: Session, user_id: int) -> Dict[str, Any]:
        """Execute action node - performs an action."""
        config = node.get("data", {})
        action_type = config.get("actionType", "")
        
        result = {"status": "success", "output": {}}
        
        try:
            if action_type == "create_task":
                task_data = TaskCreate(
                    title=config.get("taskTitle", "Workflow Task"),
                    description=config.get("taskDescription", ""),
                    priority=config.get("priority", "medium")
                )
                task = task_service.create(db, task_data, user_id)
                result["output"] = {"task_id": task.id, "message": "Task created successfully"}
                
            elif action_type == "send_notification":
                message = config.get("message", "Workflow notification")
                # In production, send actual notification
                result["output"] = {"message": message, "sent": True}
                
            elif action_type == "send_email":
                subject = config.get("subject", "Workflow Email")
                body = config.get("body", "")
                # In production, send actual email
                result["output"] = {"subject": subject, "sent": True, "note": "Email simulation"}
                
            else:
                result["output"] = {"message": f"Unknown action type: {action_type}"}
                
        except Exception as e:
            result = {"status": "error", "error": str(e)}
        
        return result
    
    @staticmethod
    async def execute_condition(node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute condition node - evaluates condition."""
        config = node.get("data", {})
        condition = config.get("condition", "")
        
        # Simple condition evaluation (in production, use proper expression evaluator)
        condition_met = True  # Simplified for demo
        
        return {
            "status": "success",
            "output": {"condition_met": condition_met, "condition": condition}
        }
    
    @staticmethod
    async def execute_delay(node: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute delay node - waits for specified time."""
        config = node.get("data", {})
        delay_seconds = config.get("delaySeconds", 0)
        
        if delay_seconds > 0 and delay_seconds <= 300:  # Max 5 minutes for demo
            await asyncio.sleep(delay_seconds)
        
        return {
            "status": "success",
            "output": {"delayed_seconds": delay_seconds}
        }


class AutomationEngine:
    """Engine for executing workflows."""
    
    def __init__(self):
        self.executor = WorkflowNodeExecutor()
        self._running = False
    
    async def execute_workflow(
        self, 
        db: Session, 
        workflow: Workflow, 
        trigger_data: Dict[str, Any] = None
    ) -> WorkflowExecution:
        """Execute a workflow."""
        # Create execution record
        execution = workflow_execution_service.create_execution(
            db, workflow.id, trigger_data or {}
        )
        
        try:
            workflow_execution_service.start_execution(db, execution)
            workflow_execution_service.add_log(
                db, execution, f"Starting workflow: {workflow.name}"
            )
            
            nodes = workflow.nodes or []
            edges = workflow.edges or []
            
            if not nodes:
                workflow_execution_service.add_log(
                    db, execution, "No nodes to execute", "warning"
                )
                workflow_execution_service.complete_execution(db, execution, {})
                return execution
            
            # Build node lookup
            node_map = {node["id"]: node for node in nodes}
            
            # Build execution graph (simple linear for now)
            # Find trigger node (entry point)
            start_node = None
            for node in nodes:
                if node.get("type") == "trigger":
                    start_node = node
                    break
            
            if not start_node:
                start_node = nodes[0]  # Use first node if no trigger
            
            # Execute workflow
            context = {"trigger_data": trigger_data, "results": {}}
            executed_nodes = set()
            
            await self._execute_node_chain(
                db, workflow, execution, start_node, node_map, edges, 
                context, executed_nodes
            )
            
            # Mark as completed
            workflow_execution_service.complete_execution(
                db, execution, context.get("results", {})
            )
            workflow_execution_service.add_log(
                db, execution, "Workflow completed successfully"
            )
            
        except Exception as e:
            workflow_execution_service.add_log(
                db, execution, f"Execution failed: {str(e)}", "error"
            )
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(e)
            db.commit()
        
        return execution
    
    async def _execute_node_chain(
        self,
        db: Session,
        workflow: Workflow,
        execution: WorkflowExecution,
        current_node: Dict[str, Any],
        node_map: Dict[str, Any],
        edges: List[Dict[str, Any]],
        context: Dict[str, Any],
        executed_nodes: set
    ):
        """Recursively execute node chain."""
        node_id = current_node["id"]
        
        if node_id in executed_nodes:
            return  # Avoid cycles
        
        executed_nodes.add(node_id)
        node_type = current_node.get("type", "")
        
        workflow_execution_service.add_log(
            db, execution, f"Executing node: {current_node.get('data', {}).get('label', node_id)} ({node_type})"
        )
        
        # Execute node based on type
        result = None
        
        if node_type == "trigger":
            result = await self.executor.execute_trigger(current_node, context)
        elif node_type == "ai_agent":
            result = await self.executor.execute_ai_agent(current_node, context)
        elif node_type == "action":
            result = await self.executor.execute_action(
                current_node, context, db, workflow.owner_id
            )
        elif node_type == "condition":
            result = await self.executor.execute_condition(current_node, context)
        elif node_type == "delay":
            result = await self.executor.execute_delay(current_node, context)
        else:
            result = {"status": "success", "output": {}}
        
        # Store result in context
        context["results"][node_id] = result
        
        # Find next nodes
        next_nodes = []
        for edge in edges:
            if edge.get("source") == node_id:
                target_id = edge.get("target")
                if target_id in node_map:
                    next_nodes.append(node_map[target_id])
        
        # Execute next nodes
        for next_node in next_nodes:
            await self._execute_node_chain(
                db, workflow, execution, next_node, node_map, edges,
                context, executed_nodes
            )
    
    async def run_scheduled_workflows(self, db: Session):
        """Check and run scheduled workflows."""
        # Get all active workflows with schedule triggers
        workflows = db.query(Workflow).filter(
            Workflow.is_active == True,
            Workflow.status == WorkflowStatus.ACTIVE,
            Workflow.trigger_type == "schedule"
        ).all()
        
        for workflow in workflows:
            # Check if schedule conditions are met
            trigger_config = workflow.trigger_config or {}
            schedule = trigger_config.get("schedule", "")
            
            # In production, use proper cron parsing
            # For demo, run if schedule is "* * * * *" (every minute)
            if schedule == "* * * * *":
                await self.execute_workflow(db, workflow, {"trigger": "schedule"})
    
    def start_scheduler(self):
        """Start the workflow scheduler."""
        self._running = True
        # In production, use proper scheduling (APScheduler, Celery Beat, etc.)
        # For demo, this is a placeholder
    
    def stop_scheduler(self):
        """Stop the workflow scheduler."""
        self._running = False


automation_engine = AutomationEngine()

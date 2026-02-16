from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from ..models import Workflow, WorkflowExecution, WorkflowCreate, WorkflowUpdate, WorkflowGraph
from ..models.models import generate_uuid
import json


class WorkflowService:
    def __init__(self, db: Session):
        self.db = db

    def create_workflow(self, workflow_data: WorkflowCreate, user_id: str) -> Workflow:
        workflow = Workflow(
            name=workflow_data.name,
            description=workflow_data.description,
            graph=workflow_data.graph.model_dump() if workflow_data.graph else {"nodes": [], "edges": []},
            variables=workflow_data.variables,
            owner_id=user_id
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        return workflow

    def get_workflow(self, workflow_id: str) -> Optional[Workflow]:
        return self.db.query(Workflow).filter(Workflow.id == workflow_id).first()

    def get_user_workflows(self, user_id: str) -> List[Workflow]:
        return self.db.query(Workflow).filter(Workflow.owner_id == user_id).all()

    def update_workflow(self, workflow_id: str, workflow_data: WorkflowUpdate) -> Optional[Workflow]:
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return None

        update_data = workflow_data.model_dump(exclude_unset=True)
        if "graph" in update_data and update_data["graph"]:
            update_data["graph"] = update_data["graph"].model_dump() if hasattr(update_data["graph"], "model_dump") else update_data["graph"]

        for key, value in update_data.items():
            setattr(workflow, key, value)

        self.db.commit()
        self.db.refresh(workflow)
        return workflow

    def delete_workflow(self, workflow_id: str) -> bool:
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return False
        self.db.delete(workflow)
        self.db.commit()
        return True

    def create_execution(self, workflow_id: str, input_data: Dict[str, Any]) -> WorkflowExecution:
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            input_data=input_data,
            status="pending"
        )
        self.db.add(execution)
        self.db.commit()
        self.db.refresh(execution)
        return execution

    def update_execution(self, execution_id: str, **kwargs) -> Optional[WorkflowExecution]:
        execution = self.db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()
        if not execution:
            return None

        for key, value in kwargs.items():
            setattr(execution, key, value)

        self.db.commit()
        self.db.refresh(execution)
        return execution

    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]:
        return self.db.query(WorkflowExecution).filter(WorkflowExecution.id == execution_id).first()

    def get_workflow_executions(self, workflow_id: str) -> List[WorkflowExecution]:
        return self.db.query(WorkflowExecution).filter(WorkflowExecution.workflow_id == workflow_id).order_by(WorkflowExecution.created_at.desc()).limit(50).all()

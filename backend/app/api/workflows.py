from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..models import (
    WorkflowCreate, WorkflowUpdate, WorkflowResponse,
    WorkflowExecuteRequest, WorkflowExecuteResponse
)
from ..services import WorkflowService
from ..services.workflow_engine import WorkflowEngine
from .auth import get_current_user
from ..models.models import User, Workflow

router = APIRouter(prefix="/workflows", tags=["工作流"])


@router.post("", response_model=WorkflowResponse)
def create_workflow(
    workflow_data: WorkflowCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建工作流"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.create_workflow(workflow_data, current_user.id)
    return workflow


@router.get("", response_model=List[WorkflowResponse])
def list_workflows(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的工作流列表"""
    workflow_service = WorkflowService(db)
    workflows = workflow_service.get_user_workflows(current_user.id)
    return workflows


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工作流详情"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(workflow_id)

    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问此工作流")

    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(
    workflow_id: str,
    workflow_data: WorkflowUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新工作流"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(workflow_id)

    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此工作流")

    updated_workflow = workflow_service.update_workflow(workflow_id, workflow_data)
    return updated_workflow


@router.delete("/{workflow_id}")
def delete_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除工作流"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(workflow_id)

    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除此工作流")

    workflow_service.delete_workflow(workflow_id)
    return {"message": "删除成功"}


@router.post("/{workflow_id}/execute", response_model=WorkflowExecuteResponse)
async def execute_workflow(
    workflow_id: str,
    execute_data: WorkflowExecuteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """执行工作流"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(workflow_id)

    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权执行此工作流")

    engine = WorkflowEngine(db)
    result = await engine.execute(workflow_id, execute_data.input_data)

    return {
        "execution_id": result["execution_id"],
        "status": result["status"],
        "output_data": result.get("output_data"),
        "execution_log": result.get("execution_log"),
        "error_message": result.get("error")
    }


@router.get("/{workflow_id}/executions")
def list_executions(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工作流执行历史"""
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(workflow_id)

    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问")

    executions = workflow_service.get_workflow_executions(workflow_id)
    return executions

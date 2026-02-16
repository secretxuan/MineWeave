from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from ..core.database import get_db
from ..models import AppCreate, AppResponse, AppChatRequest, AppChatResponse
from ..services import AppService, WorkflowService
from ..services.workflow_engine import WorkflowEngine
from .auth import get_current_user
from ..models.models import User

router = APIRouter(prefix="/apps", tags=["应用"])


@router.post("", response_model=AppResponse)
def create_app(
    app_data: AppCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建应用"""
    # 验证工作流存在
    workflow_service = WorkflowService(db)
    workflow = workflow_service.get_workflow(app_data.workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="工作流不存在")

    if workflow.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权使用此工作流")

    app_service = AppService(db)
    app = app_service.create_app(app_data, current_user.id)
    return app


@router.get("", response_model=List[AppResponse])
def list_apps(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的应用列表"""
    app_service = AppService(db)
    apps = app_service.get_user_apps(current_user.id)
    return apps


@router.get("/{app_id}", response_model=AppResponse)
def get_app(
    app_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取应用详情"""
    app_service = AppService(db)
    app = app_service.get_app(app_id)

    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")

    if app.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问")

    return app


@router.delete("/{app_id}")
def delete_app(
    app_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除应用"""
    app_service = AppService(db)
    app = app_service.get_app(app_id)

    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")

    if app.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除")

    app_service.delete_app(app_id)
    return {"message": "删除成功"}


@router.post("/{app_id}/regenerate-key")
def regenerate_api_key(
    app_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """重新生成API Key"""
    app_service = AppService(db)
    app = app_service.get_app(app_id)

    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")

    if app.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作")

    new_key = app_service.regenerate_api_key(app_id)
    return {"api_key": new_key}


# 公开的API端点（通过API Key认证）
@router.post("/chat/{app_id}", response_model=AppChatResponse)
async def chat(
    app_id: str,
    chat_data: AppChatRequest,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """通过API调用应用"""
    app_service = AppService(db)
    app = app_service.get_app(app_id)

    if not app:
        raise HTTPException(status_code=404, detail="应用不存在")

    # 验证API Key
    if authorization:
        api_key = authorization.replace("Bearer ", "") if authorization.startswith("Bearer ") else authorization
        if api_key != app.api_key:
            raise HTTPException(status_code=401, detail="无效的API Key")
    else:
        raise HTTPException(status_code=401, detail="缺少API Key")

    if not app.is_active:
        raise HTTPException(status_code=403, detail="应用已禁用")

    # 执行工作流
    engine = WorkflowEngine(db)
    result = await engine.execute(
        app.workflow_id,
        {
            "message": chat_data.message,
            "session_id": chat_data.session_id,
            **chat_data.variables
        }
    )

    if result["status"] == "failed":
        raise HTTPException(status_code=500, detail=result.get("error", "执行失败"))

    # 提取响应内容
    output = result.get("output_data", {})
    content = output.get("content", output.get("result", str(output)))

    return {
        "content": content,
        "session_id": chat_data.session_id or result["execution_id"]
    }

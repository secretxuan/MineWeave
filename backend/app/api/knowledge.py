from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from ..core.database import get_db
from ..core.config import settings
from ..models import (
    KnowledgeBaseCreate, KnowledgeBaseResponse,
    DocumentResponse, KnowledgeSearchRequest, KnowledgeSearchResponse
)
from ..services import KnowledgeService
from .auth import get_current_user
from ..models.models import User
import os
import aiofiles
import uuid

router = APIRouter(prefix="/knowledge", tags=["知识库"])


@router.post("", response_model=KnowledgeBaseResponse)
def create_knowledge_base(
    kb_data: KnowledgeBaseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建知识库"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.create_knowledge_base(
        name=kb_data.name,
        description=kb_data.description,
        user_id=current_user.id,
        chunk_size=kb_data.chunk_size,
        chunk_overlap=kb_data.chunk_overlap
    )

    return {
        **kb.__dict__,
        "documents_count": 0
    }


@router.get("", response_model=List[KnowledgeBaseResponse])
def list_knowledge_bases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的知识库列表"""
    knowledge_service = KnowledgeService(db)
    kbs = knowledge_service.get_user_knowledge_bases(current_user.id)

    result = []
    for kb in kbs:
        documents = knowledge_service.get_documents(kb.id)
        result.append({
            **kb.__dict__,
            "documents_count": len(documents)
        })

    return result


@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)
def get_knowledge_base(
    kb_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取知识库详情"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.get_knowledge_base(kb_id)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    if kb.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问")

    documents = knowledge_service.get_documents(kb_id)
    return {
        **kb.__dict__,
        "documents_count": len(documents)
    }


@router.delete("/{kb_id}")
def delete_knowledge_base(
    kb_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除知识库"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.get_knowledge_base(kb_id)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    if kb.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除")

    knowledge_service.delete_knowledge_base(kb_id)
    return {"message": "删除成功"}


@router.post("/{kb_id}/documents", response_model=DocumentResponse)
async def upload_document(
    kb_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传文档到知识库"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.get_knowledge_base(kb_id)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    if kb.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权上传")

    # 检查文件大小
    if file.size and file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制")

    # 确定文件类型
    filename = file.filename
    file_ext = filename.split(".")[-1].lower() if "." in filename else "txt"

    # 保存文件
    upload_dir = os.path.join(settings.UPLOAD_DIR, kb_id)
    os.makedirs(upload_dir, exist_ok=True)

    file_id = str(uuid.uuid4())
    file_path = os.path.join(upload_dir, f"{file_id}.{file_ext}")

    async with aiofiles.open(file_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    # 处理文档
    try:
        document = await knowledge_service.add_document(
            kb_id=kb_id,
            file_path=file_path,
            filename=filename,
            file_type=file_ext,
            file_size=len(content)
        )
        return document
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")


@router.get("/{kb_id}/documents", response_model=List[DocumentResponse])
def list_documents(
    kb_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取知识库的文档列表"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.get_knowledge_base(kb_id)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    if kb.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问")

    documents = knowledge_service.get_documents(kb_id)
    return documents


@router.post("/{kb_id}/search", response_model=KnowledgeSearchResponse)
def search_knowledge(
    kb_id: str,
    search_data: KnowledgeSearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """搜索知识库"""
    knowledge_service = KnowledgeService(db)
    kb = knowledge_service.get_knowledge_base(kb_id)

    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")

    if kb.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问")

    results = knowledge_service.search(
        kb_id=kb_id,
        query=search_data.query,
        top_k=search_data.top_k,
        score_threshold=search_data.score_threshold
    )

    return {"results": results}

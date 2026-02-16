from fastapi import APIRouter
from ..nodes import NODE_CATEGORIES, NODE_DEFINITIONS

router = APIRouter(prefix="/nodes", tags=["节点"])


@router.get("/categories")
def get_node_categories():
    """获取节点分类"""
    return NODE_CATEGORIES


@router.get("/definitions")
def get_node_definitions():
    """获取所有节点定义"""
    return NODE_DEFINITIONS


@router.get("/definitions/{node_type}")
def get_node_definition(node_type: str):
    """获取单个节点定义"""
    if node_type not in NODE_DEFINITIONS:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="节点类型不存在")
    return NODE_DEFINITIONS[node_type]

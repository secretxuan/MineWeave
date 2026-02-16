from fastapi import APIRouter
from .auth import router as auth_router, get_current_user, get_current_user_optional
from .users import router as users_router
from .workflows import router as workflows_router
from .knowledge import router as knowledge_router
from .apps import router as apps_router
from .nodes import router as nodes_router

api_router = APIRouter()

api_router.include_router(users_router)
api_router.include_router(workflows_router)
api_router.include_router(knowledge_router)
api_router.include_router(apps_router)
api_router.include_router(nodes_router)

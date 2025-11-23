"""API 路由"""

from fastapi import APIRouter
from .graphs import router as graphs_router
from .state import router as state_router
from .checkpoints import router as checkpoints_router

# 主路由器
api_router = APIRouter(prefix="/api/v1")

# 注册子路由
api_router.include_router(graphs_router)
api_router.include_router(state_router)
api_router.include_router(checkpoints_router)

__all__ = ["api_router"]


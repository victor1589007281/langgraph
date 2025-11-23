"""状态管理 API 路由"""

from fastapi import APIRouter, HTTPException
import logging

from app.models.schemas import (
    StateGetRequest,
    StateGetResponse,
    StateUpdateRequest,
    StateUpdateResponse,
)
from app.services.graph_manager import graph_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/state", tags=["State"])


@router.post("/get", response_model=StateGetResponse)
async def get_state(request: StateGetRequest):
    """获取当前状态"""
    try:
        graph = graph_manager.get_graph(request.graph_id)
        
        config = {"configurable": {"thread_id": request.thread_id}}
        state = graph.get_state(config)
        
        return StateGetResponse(
            values=state.values,
            next_nodes=list(state.next) if state.next else [],
            checkpoint_id=state.config["configurable"].get("checkpoint_id", ""),
            metadata=state.metadata or {}
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"获取状态失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update", response_model=StateUpdateResponse)
async def update_state(request: StateUpdateRequest):
    """更新状态"""
    try:
        graph = graph_manager.get_graph(request.graph_id)
        
        config = {"configurable": {"thread_id": request.thread_id}}
        updated_config = graph.update_state(
            config,
            request.values,
            as_node=request.as_node
        )
        
        checkpoint_id = updated_config["configurable"].get("checkpoint_id", "")
        
        return StateUpdateResponse(
            checkpoint_id=checkpoint_id,
            message="状态更新成功"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"更新状态失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


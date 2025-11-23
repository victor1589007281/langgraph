"""Checkpoint 管理 API 路由"""

from fastapi import APIRouter, HTTPException
import logging
from datetime import datetime

from app.models.schemas import (
    CheckpointListRequest,
    CheckpointListResponse,
    CheckpointInfo,
)
from app.services.graph_manager import graph_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/checkpoints", tags=["Checkpoints"])


@router.post("/list", response_model=CheckpointListResponse)
async def list_checkpoints(request: CheckpointListRequest):
    """列出 Checkpoint"""
    try:
        graph = graph_manager.get_graph(request.graph_id)
        
        config = {"configurable": {"thread_id": request.thread_id}}
        checkpoints = list(graph.checkpointer.list(config, limit=request.limit))
        
        checkpoint_infos = [
            CheckpointInfo(
                checkpoint_id=cp.config["configurable"]["checkpoint_id"],
                timestamp=cp.checkpoint["ts"],
                step=cp.metadata.get("step", -1),
                metadata=cp.metadata
            )
            for cp in checkpoints
        ]
        
        return CheckpointListResponse(
            checkpoints=checkpoint_infos,
            total=len(checkpoint_infos)
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"列出 Checkpoint 失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{graph_id}/{thread_id}/{checkpoint_id}")
async def get_checkpoint(graph_id: str, thread_id: str, checkpoint_id: str):
    """获取特定 Checkpoint"""
    try:
        graph = graph_manager.get_graph(graph_id)
        
        config = {
            "configurable": {
                "thread_id": thread_id,
                "checkpoint_id": checkpoint_id
            }
        }
        
        checkpoint_tuple = graph.checkpointer.get(config)
        
        if checkpoint_tuple is None:
            raise HTTPException(status_code=404, detail="Checkpoint 不存在")
        
        return {
            "checkpoint_id": checkpoint_id,
            "timestamp": checkpoint_tuple.checkpoint["ts"],
            "channel_values": checkpoint_tuple.checkpoint["channel_values"],
            "metadata": checkpoint_tuple.metadata
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"获取 Checkpoint 失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


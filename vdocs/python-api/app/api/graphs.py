"""图管理 API 路由"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Any, Dict
import time
import logging

from app.models.schemas import (
    GraphDefinition,
    GraphCreateResponse,
    GraphInvokeRequest,
    GraphInvokeResponse,
    GraphStreamRequest,
)
from app.services.graph_manager import graph_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/graphs", tags=["Graphs"])


@router.post("/", response_model=GraphCreateResponse)
async def create_graph(definition: GraphDefinition):
    """创建图"""
    try:
        graph_id = graph_manager.create_graph(
            name=definition.name,
            state_schema=definition.state_schema,
            nodes=[node.dict() for node in definition.nodes],
            edges=[edge.dict() for edge in definition.edges],
            conditional_edges=[ce.dict() for ce in definition.conditional_edges],
            entry_point=definition.entry_point,
            checkpointer_type=definition.checkpointer
        )
        
        return GraphCreateResponse(
            graph_id=graph_id,
            name=definition.name,
            status="success",
            message="图创建成功"
        )
    except Exception as e:
        logger.error(f"创建图失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/")
async def list_graphs():
    """列出所有图"""
    return {"graphs": graph_manager.list_graphs()}


@router.get("/{graph_id}")
async def get_graph_info(graph_id: str):
    """获取图信息"""
    try:
        graph = graph_manager.get_graph(graph_id)
        return {
            "graph_id": graph_id,
            "status": "active"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{graph_id}")
async def delete_graph(graph_id: str):
    """删除图"""
    graph_manager.delete_graph(graph_id)
    return {"message": "图删除成功"}


@router.post("/invoke", response_model=GraphInvokeResponse)
async def invoke_graph(request: GraphInvokeRequest):
    """执行图"""
    try:
        graph = graph_manager.get_graph(request.graph_id)
        
        # 准备配置
        config = request.config or {}
        if request.thread_id:
            config.setdefault("configurable", {})["thread_id"] = request.thread_id
        
        # 执行图
        start_time = time.time()
        result = graph.invoke(request.input, config=config)
        execution_time = time.time() - start_time
        
        # 获取 checkpoint_id
        checkpoint_id = None
        if config.get("configurable", {}).get("thread_id"):
            checkpoint_id = config.get("configurable", {}).get("checkpoint_id")
        
        return GraphInvokeResponse(
            output=result,
            checkpoint_id=checkpoint_id,
            execution_time=execution_time
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"执行图失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def stream_graph(request: GraphStreamRequest):
    """流式执行图"""
    try:
        graph = graph_manager.get_graph(request.graph_id)
        
        # 准备配置
        config = request.config or {}
        if request.thread_id:
            config.setdefault("configurable", {})["thread_id"] = request.thread_id
        
        # 流式执行
        from fastapi.responses import StreamingResponse
        import json
        
        async def generate():
            try:
                for chunk in graph.stream(
                    request.input,
                    config=config,
                    stream_mode=request.stream_mode
                ):
                    yield f"data: {json.dumps(chunk)}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                logger.error(f"流式执行失败: {str(e)}")
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream"
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"流式执行图失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


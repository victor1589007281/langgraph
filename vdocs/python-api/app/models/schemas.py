"""API 数据模型"""

from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field


# ==================== 通用模型 ====================

class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    timestamp: str


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None


# ==================== 图定义模型 ====================

class NodeDefinition(BaseModel):
    """节点定义"""
    name: str = Field(..., description="节点名称")
    function: str = Field(..., description="节点函数（Python 代码）")
    retry_attempts: int = Field(default=0, description="重试次数")
    timeout: int = Field(default=60, description="超时时间（秒）")


class EdgeDefinition(BaseModel):
    """边定义"""
    source: str = Field(..., description="起始节点")
    target: str = Field(..., description="目标节点")


class ConditionalEdgeDefinition(BaseModel):
    """条件边定义"""
    source: str = Field(..., description="起始节点")
    condition: str = Field(..., description="条件函数（Python 代码）")
    mapping: Dict[str, str] = Field(..., description="条件值到目标节点的映射")


class GraphDefinition(BaseModel):
    """图定义"""
    name: str = Field(..., description="图名称")
    state_schema: Dict[str, str] = Field(..., description="状态模式定义")
    nodes: List[NodeDefinition] = Field(..., description="节点列表")
    edges: List[EdgeDefinition] = Field(default_factory=list, description="边列表")
    conditional_edges: List[ConditionalEdgeDefinition] = Field(
        default_factory=list, description="条件边列表"
    )
    entry_point: str = Field(..., description="入口节点")
    checkpointer: Literal["memory", "sqlite", "postgres"] = Field(
        default="memory", description="Checkpoint 类型"
    )


class GraphCreateResponse(BaseModel):
    """图创建响应"""
    graph_id: str
    name: str
    status: str
    message: str


# ==================== 图执行模型 ====================

class GraphInvokeRequest(BaseModel):
    """图执行请求"""
    graph_id: str = Field(..., description="图 ID")
    input: Dict[str, Any] = Field(..., description="输入数据")
    config: Optional[Dict[str, Any]] = Field(default=None, description="配置")
    thread_id: Optional[str] = Field(default=None, description="会话 ID")


class GraphInvokeResponse(BaseModel):
    """图执行响应"""
    output: Dict[str, Any]
    checkpoint_id: Optional[str] = None
    execution_time: float


class GraphStreamRequest(BaseModel):
    """图流式执行请求"""
    graph_id: str = Field(..., description="图 ID")
    input: Dict[str, Any] = Field(..., description="输入数据")
    config: Optional[Dict[str, Any]] = Field(default=None, description="配置")
    thread_id: Optional[str] = Field(default=None, description="会话 ID")
    stream_mode: Literal["values", "updates", "debug"] = Field(
        default="values", description="流式模式"
    )


# ==================== 状态管理模型 ====================

class StateGetRequest(BaseModel):
    """获取状态请求"""
    graph_id: str
    thread_id: str


class StateGetResponse(BaseModel):
    """获取状态响应"""
    values: Dict[str, Any]
    next_nodes: List[str]
    checkpoint_id: str
    metadata: Dict[str, Any]


class StateUpdateRequest(BaseModel):
    """更新状态请求"""
    graph_id: str
    thread_id: str
    values: Dict[str, Any]
    as_node: Optional[str] = None


class StateUpdateResponse(BaseModel):
    """更新状态响应"""
    checkpoint_id: str
    message: str


# ==================== Checkpoint 管理模型 ====================

class CheckpointListRequest(BaseModel):
    """列出 Checkpoint 请求"""
    graph_id: str
    thread_id: str
    limit: int = Field(default=10, ge=1, le=100)


class CheckpointInfo(BaseModel):
    """Checkpoint 信息"""
    checkpoint_id: str
    timestamp: str
    step: int
    metadata: Dict[str, Any]


class CheckpointListResponse(BaseModel):
    """列出 Checkpoint 响应"""
    checkpoints: List[CheckpointInfo]
    total: int


# ==================== 中断和恢复模型 ====================

class GraphInterruptRequest(BaseModel):
    """中断图执行请求"""
    graph_id: str
    thread_id: str


class GraphResumeRequest(BaseModel):
    """恢复图执行请求"""
    graph_id: str
    thread_id: str
    checkpoint_id: Optional[str] = None
    input: Optional[Dict[str, Any]] = None


# ==================== 预构建 Agent 模型 ====================

class CreateReactAgentRequest(BaseModel):
    """创建 ReAct Agent 请求"""
    name: str = Field(..., description="Agent 名称")
    model: str = Field(default="anthropic/claude-3-7-sonnet-latest", description="模型名称")
    tools: List[str] = Field(..., description="工具列表（函数名）")
    system_prompt: Optional[str] = Field(default=None, description="系统提示")
    checkpointer: Literal["memory", "sqlite", "postgres"] = Field(
        default="memory", description="Checkpoint 类型"
    )


class ChatRequest(BaseModel):
    """聊天请求"""
    agent_id: str = Field(..., description="Agent ID")
    message: str = Field(..., description="用户消息")
    thread_id: Optional[str] = Field(default=None, description="会话 ID")


class ChatResponse(BaseModel):
    """聊天响应"""
    response: str
    thread_id: str
    checkpoint_id: str


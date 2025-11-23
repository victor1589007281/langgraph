"""图管理服务"""

import uuid
from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.postgres import PostgresSaver
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class GraphManager:
    """图管理器"""
    
    def __init__(self):
        self.graphs: Dict[str, Any] = {}
        self.checkpointers: Dict[str, Any] = {}
    
    def create_graph(
        self,
        name: str,
        state_schema: Dict[str, str],
        nodes: list,
        edges: list,
        conditional_edges: list,
        entry_point: str,
        checkpointer_type: str = "memory"
    ) -> str:
        """创建图"""
        graph_id = str(uuid.uuid4())
        
        try:
            # 创建状态模式
            from typing_extensions import TypedDict
            StateClass = type('State', (TypedDict,), {
                '__annotations__': state_schema
            })
            
            # 创建 StateGraph
            graph = StateGraph(StateClass)
            
            # 添加节点
            for node in nodes:
                node_func = self._create_node_function(node['function'])
                graph.add_node(node['name'], node_func)
            
            # 添加边
            for edge in edges:
                if edge['source'] == 'START':
                    graph.add_edge(START, edge['target'])
                elif edge['target'] == 'END':
                    graph.add_edge(edge['source'], END)
                else:
                    graph.add_edge(edge['source'], edge['target'])
            
            # 添加条件边
            for cond_edge in conditional_edges:
                condition_func = self._create_condition_function(cond_edge['condition'])
                graph.add_conditional_edges(
                    cond_edge['source'],
                    condition_func,
                    cond_edge['mapping']
                )
            
            # 设置入口点
            if entry_point != 'START':
                graph.add_edge(START, entry_point)
            
            # 创建 Checkpointer
            checkpointer = self._create_checkpointer(checkpointer_type)
            self.checkpointers[graph_id] = checkpointer
            
            # 编译图
            compiled_graph = graph.compile(checkpointer=checkpointer)
            
            # 保存图
            self.graphs[graph_id] = {
                'id': graph_id,
                'name': name,
                'graph': compiled_graph,
                'checkpointer_type': checkpointer_type
            }
            
            logger.info(f"成功创建图: {name} (ID: {graph_id})")
            return graph_id
            
        except Exception as e:
            logger.error(f"创建图失败: {str(e)}")
            raise
    
    def get_graph(self, graph_id: str):
        """获取图"""
        if graph_id not in self.graphs:
            raise ValueError(f"图不存在: {graph_id}")
        return self.graphs[graph_id]['graph']
    
    def delete_graph(self, graph_id: str):
        """删除图"""
        if graph_id in self.graphs:
            del self.graphs[graph_id]
        if graph_id in self.checkpointers:
            del self.checkpointers[graph_id]
    
    def list_graphs(self):
        """列出所有图"""
        return [
            {
                'id': gid,
                'name': info['name'],
                'checkpointer_type': info['checkpointer_type']
            }
            for gid, info in self.graphs.items()
        ]
    
    def _create_node_function(self, code: str):
        """创建节点函数"""
        # 简化版本：直接执行 Python 代码
        # 生产环境建议使用更安全的沙箱环境
        local_vars = {}
        exec(code, {'__builtins__': __builtins__}, local_vars)
        
        # 假设代码定义了一个名为 'node_func' 的函数
        if 'node_func' in local_vars:
            return local_vars['node_func']
        else:
            raise ValueError("节点函数必须定义为 'node_func'")
    
    def _create_condition_function(self, code: str):
        """创建条件函数"""
        local_vars = {}
        exec(code, {'__builtins__': __builtins__}, local_vars)
        
        if 'condition_func' in local_vars:
            return local_vars['condition_func']
        else:
            raise ValueError("条件函数必须定义为 'condition_func'")
    
    def _create_checkpointer(self, checkpointer_type: str):
        """创建 Checkpointer"""
        if checkpointer_type == "memory":
            return MemorySaver()
        elif checkpointer_type == "sqlite":
            return SqliteSaver.from_conn_string(settings.SQLITE_DB_PATH)
        elif checkpointer_type == "postgres":
            return PostgresSaver.from_conn_string(settings.DATABASE_URL)
        else:
            raise ValueError(f"不支持的 Checkpointer 类型: {checkpointer_type}")


# 全局图管理器实例
graph_manager = GraphManager()


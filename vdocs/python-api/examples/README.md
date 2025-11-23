# API 使用示例

本目录包含了使用 LangGraph RESTful API 的各种示例。

## 🚀 快速开始

### 1. 启动 API 服务

```bash
cd ..
./deploy.sh deploy
```

### 2. 安装 Python requests 库

```bash
pip install requests
```

### 3. 运行示例

```bash
# 简单聊天机器人
python simple_chatbot.py

# 条件工作流
python conditional_workflow.py
```

---

## 📚 示例说明

### simple_chatbot.py

演示如何：
- 创建一个简单的聊天机器人图
- 发送消息并接收响应
- 查看对话历史
- 使用 thread_id 维护会话

**功能**：
- ✅ 图创建
- ✅ 同步执行
- ✅ 状态查询
- ✅ 会话管理

### conditional_workflow.py

演示如何：
- 创建带条件分支的工作流
- 根据条件路由到不同节点
- 处理动态逻辑

**功能**：
- ✅ 条件边
- ✅ 动态路由
- ✅ 多节点协作

---

## 🔧 更多示例（待开发）

### streaming_example.py

演示流式执行：
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/graphs/stream",
    json={
        "graph_id": "xxx",
        "input": {"message": "hello"},
        "stream_mode": "values"
    },
    stream=True
)

for line in response.iter_lines():
    if line:
        print(line.decode('utf-8'))
```

### checkpoint_example.py

演示 Checkpoint 管理：
```python
# 列出所有 checkpoints
response = requests.post(
    "http://localhost:8000/api/v1/checkpoints/list",
    json={
        "graph_id": "xxx",
        "thread_id": "user-001",
        "limit": 10
    }
)

# 从特定 checkpoint 恢复
response = requests.post(
    "http://localhost:8000/api/v1/graphs/invoke",
    json={
        "graph_id": "xxx",
        "input": None,
        "config": {
            "configurable": {
                "thread_id": "user-001",
                "checkpoint_id": "checkpoint-123"
            }
        }
    }
)
```

### state_management_example.py

演示状态管理：
```python
# 获取当前状态
response = requests.post(
    "http://localhost:8000/api/v1/state/get",
    json={
        "graph_id": "xxx",
        "thread_id": "user-001"
    }
)

# 更新状态
response = requests.post(
    "http://localhost:8000/api/v1/state/update",
    json={
        "graph_id": "xxx",
        "thread_id": "user-001",
        "values": {"counter": 10},
        "as_node": "my_node"
    }
)
```

---

## 📝 注意事项

1. **确保 API 服务已启动**
   ```bash
   curl http://localhost:8000/health
   ```

2. **修改 BASE_URL**
   如果 API 不在 localhost:8000，修改示例中的 `BASE_URL`

3. **错误处理**
   示例代码包含了基本的错误处理，生产环境建议添加更完善的异常处理

4. **安全性**
   示例中没有包含 API Key 认证，生产环境请添加认证

---

## 🔗 相关资源

- [API 文档](http://localhost:8000/docs)
- [主 README](../README.md)
- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)


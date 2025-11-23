# LangGraph RESTful API

> 🚀 将 LangGraph 的所有能力封装为 RESTful API，支持 Docker 容器化部署

## 📋 项目简介

本项目使用 **FastAPI** 框架将 **LangGraph** 的核心功能封装为 RESTful API，提供：

- ✅ **图定义和管理** - 动态创建、删除图工作流
- ✅ **图执行** - 同步执行和流式执行
- ✅ **状态管理** - 获取和更新图状态
- ✅ **Checkpoint 管理** - 状态快照和恢复
- ✅ **多种存储** - 支持内存、SQLite、PostgreSQL
- ✅ **容器化部署** - Docker + docker-compose 一键部署
- ✅ **完整文档** - Swagger UI 和 ReDoc

---

## 🏗️ 项目架构

```
python-api/
├── app/
│   ├── api/              # API 路由
│   │   ├── graphs.py     # 图管理
│   │   ├── state.py      # 状态管理
│   │   └── checkpoints.py # Checkpoint 管理
│   ├── core/             # 核心配置
│   │   └── config.py     # 配置管理
│   ├── models/           # 数据模型
│   │   └── schemas.py    # Pydantic 模型
│   ├── services/         # 业务逻辑
│   │   └── graph_manager.py # 图管理器
│   └── main.py           # FastAPI 应用入口
├── data/                 # 数据目录
├── Dockerfile            # Docker 镜像定义
├── docker-compose.yml    # 容器编排
├── requirements.txt      # Python 依赖
├── deploy.sh            # 一键部署脚本
└── README.md            # 本文件
```

---

## 🚀 快速开始

### 方式一：一键部署（推荐）

```bash
# 1. 进入项目目录
cd vdocs/python-api

# 2. 一键部署
./deploy.sh deploy

# 服务将自动启动：
# - API 服务: http://localhost:8000
# - API 文档: http://localhost:8000/docs
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
```

### 方式二：手动部署

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置你的 API Keys

# 2. 启动服务
docker-compose up -d

# 3. 查看日志
docker-compose logs -f api
```

### 方式三：本地开发

```bash
# 1. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
export ANTHROPIC_API_KEY=your_key_here
export OPENAI_API_KEY=your_key_here

# 4. 启动开发服务器
python -m app.main

# 或使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📖 API 使用示例

### 1. 健康检查

```bash
curl http://localhost:8000/health
```

响应：
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-11-23T00:00:00"
}
```

### 2. 创建图

```bash
curl -X POST http://localhost:8000/api/v1/graphs/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "simple_graph",
    "state_schema": {
      "input": "str",
      "output": "str"
    },
    "nodes": [
      {
        "name": "process",
        "function": "def node_func(state):\n    return {\"output\": state[\"input\"].upper()}"
      }
    ],
    "edges": [
      {"source": "START", "target": "process"},
      {"source": "process", "target": "END"}
    ],
    "conditional_edges": [],
    "entry_point": "process",
    "checkpointer": "memory"
  }'
```

响应：
```json
{
  "graph_id": "abc-123-def-456",
  "name": "simple_graph",
  "status": "success",
  "message": "图创建成功"
}
```

### 3. 执行图

```bash
curl -X POST http://localhost:8000/api/v1/graphs/invoke \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "abc-123-def-456",
    "input": {"input": "hello world"},
    "thread_id": "user-001"
  }'
```

响应：
```json
{
  "output": {
    "input": "hello world",
    "output": "HELLO WORLD"
  },
  "checkpoint_id": "xyz-789",
  "execution_time": 0.123
}
```

### 4. 流式执行

```bash
curl -X POST http://localhost:8000/api/v1/graphs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "abc-123-def-456",
    "input": {"input": "hello"},
    "stream_mode": "values"
  }'
```

返回 Server-Sent Events (SSE) 流。

### 5. 获取状态

```bash
curl -X POST http://localhost:8000/api/v1/state/get \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "abc-123-def-456",
    "thread_id": "user-001"
  }'
```

### 6. 列出 Checkpoints

```bash
curl -X POST http://localhost:8000/api/v1/checkpoints/list \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "abc-123-def-456",
    "thread_id": "user-001",
    "limit": 10
  }'
```

---

## 🛠️ 管理命令

部署脚本提供了完整的管理命令：

```bash
# 完整部署（构建 + 启动）
./deploy.sh deploy

# 启动服务
./deploy.sh start

# 停止服务
./deploy.sh stop

# 重启服务
./deploy.sh restart

# 查看日志
./deploy.sh logs

# 查看状态
./deploy.sh status

# 完全清理（包括数据）
./deploy.sh clean
```

---

## 📝 API 文档

启动服务后，访问以下地址查看完整 API 文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔧 配置说明

### 环境变量

在 `.env` 文件中配置：

```bash
# API 配置
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# 数据库配置
DATABASE_URL=postgresql://langgraph:langgraph123@postgres:5432/langgraph
SQLITE_DB_PATH=./data/checkpoints.db

# LLM API Keys（至少配置一个）
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here

# Redis 配置
REDIS_URL=redis://redis:6379

# 安全配置
API_KEY=your_api_key_here
CORS_ORIGINS=*
```

### Checkpointer 类型

支持三种 Checkpointer：

1. **memory** - 内存存储（开发/测试）
2. **sqlite** - SQLite 存储（单机部署）
3. **postgres** - PostgreSQL 存储（生产环境）

---

## 🔐 安全建议

⚠️ **生产环境部署建议**：

1. **修改默认密码**
   ```yaml
   # docker-compose.yml
   POSTGRES_PASSWORD=使用强密码
   ```

2. **启用 API Key 认证**
   ```bash
   # .env
   API_KEY=your_secure_api_key
   ```

3. **限制 CORS**
   ```bash
   # .env
   CORS_ORIGINS=https://your-domain.com
   ```

4. **使用 HTTPS**
   - 在生产环境使用 Nginx/Traefik 反向代理
   - 配置 SSL 证书

5. **限制代码执行**
   - 节点函数使用沙箱环境
   - 限制可导入的模块

---

## 📊 监控和日志

### 查看日志

```bash
# 所有服务日志
docker-compose logs -f

# API 服务日志
docker-compose logs -f api

# 数据库日志
docker-compose logs -f postgres
```

### 健康检查

```bash
# API 健康检查
curl http://localhost:8000/health

# 数据库健康检查
docker-compose exec postgres pg_isready -U langgraph
```

---

## 🐛 故障排查

### 服务无法启动

```bash
# 检查端口占用
lsof -i :8000
lsof -i :5432

# 查看详细日志
docker-compose logs api
```

### 数据库连接失败

```bash
# 检查数据库状态
docker-compose exec postgres pg_isready

# 重启数据库
docker-compose restart postgres
```

### API 响应慢

```bash
# 检查资源使用
docker stats

# 增加 worker 数量
# 编辑 Dockerfile，修改 --workers 参数
```

---

## 🧪 测试

### 运行测试

```bash
# 安装测试依赖
pip install pytest pytest-asyncio httpx

# 运行测试
pytest tests/
```

### 手动测试

使用 Swagger UI 进行交互式测试：http://localhost:8000/docs

---

## 📦 生产部署

### 使用 Kubernetes

```bash
# 创建 ConfigMap
kubectl create configmap langgraph-config --from-env-file=.env

# 部署应用
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

### 使用 Docker Swarm

```bash
# 初始化 Swarm
docker swarm init

# 部署 stack
docker stack deploy -c docker-compose.yml langgraph
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可

本项目基于 MIT 许可。

---

## 🔗 相关资源

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [Docker 官方文档](https://docs.docker.com/)

---

**最后更新**: 2025-11-23


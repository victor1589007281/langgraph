#!/bin/bash

# ===========================================
# LangGraph API 一键部署脚本
# ===========================================

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查必要的工具
check_requirements() {
    log_info "检查必要工具..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "docker-compose 未安装，请先安装 docker-compose"
        exit 1
    fi
    
    log_info "✓ 工具检查通过"
}

# 创建必要的目录
create_directories() {
    log_info "创建必要的目录..."
    mkdir -p data
    log_info "✓ 目录创建完成"
}

# 检查环境变量文件
check_env_file() {
    log_info "检查环境变量配置..."
    
    if [ ! -f .env ]; then
        log_warn ".env 文件不存在，从示例创建..."
        cat > .env << 'EOF'
# API 配置
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# 数据库配置
DATABASE_URL=postgresql://langgraph:langgraph123@postgres:5432/langgraph
SQLITE_DB_PATH=./data/checkpoints.db

# LLM API Keys（请替换为真实的 Key）
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here

# Redis 配置
REDIS_URL=redis://redis:6379

# 安全配置
API_KEY=your_api_key_here
CORS_ORIGINS=*
EOF
        log_warn "⚠️  请编辑 .env 文件，配置你的 API Keys"
    else
        log_info "✓ .env 文件已存在"
    fi
}

# 构建 Docker 镜像
build_image() {
    log_info "构建 Docker 镜像..."
    docker-compose build
    log_info "✓ 镜像构建完成"
}

# 启动服务
start_services() {
    log_info "启动服务..."
    docker-compose up -d
    log_info "✓ 服务启动成功"
}

# 等待服务就绪
wait_for_services() {
    log_info "等待服务就绪..."
    
    # 等待 API 服务
    local max_attempts=30
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            log_info "✓ API 服务就绪"
            return 0
        fi
        
        attempt=$((attempt + 1))
        echo -n "."
        sleep 2
    done
    
    log_error "服务启动超时"
    return 1
}

# 显示服务状态
show_status() {
    log_info "服务状态："
    docker-compose ps
    
    echo ""
    log_info "服务地址："
    echo "  📝 API 文档: http://localhost:8000/docs"
    echo "  🏥 健康检查: http://localhost:8000/health"
    echo "  🗄️  PostgreSQL: localhost:5432"
    echo "  📦 Redis: localhost:6379"
}

# 显示日志
show_logs() {
    log_info "查看服务日志..."
    docker-compose logs -f
}

# 停止服务
stop_services() {
    log_info "停止服务..."
    docker-compose down
    log_info "✓ 服务已停止"
}

# 完全清理
clean_all() {
    log_warn "完全清理（包括数据）..."
    read -p "确认删除所有数据？(y/N): " confirm
    
    if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
        docker-compose down -v
        rm -rf data/*
        log_info "✓ 清理完成"
    else
        log_info "取消清理"
    fi
}

# 主函数
main() {
    case "${1:-deploy}" in
        deploy)
            log_info "🚀 开始部署 LangGraph API..."
            check_requirements
            create_directories
            check_env_file
            build_image
            start_services
            wait_for_services && show_status
            ;;
        start)
            log_info "启动服务..."
            start_services
            wait_for_services && show_status
            ;;
        stop)
            stop_services
            ;;
        restart)
            log_info "重启服务..."
            stop_services
            start_services
            wait_for_services && show_status
            ;;
        logs)
            show_logs
            ;;
        status)
            show_status
            ;;
        clean)
            clean_all
            ;;
        *)
            echo "用法: $0 {deploy|start|stop|restart|logs|status|clean}"
            echo ""
            echo "命令说明："
            echo "  deploy  - 完整部署（构建 + 启动）"
            echo "  start   - 启动服务"
            echo "  stop    - 停止服务"
            echo "  restart - 重启服务"
            echo "  logs    - 查看日志"
            echo "  status  - 查看状态"
            echo "  clean   - 完全清理"
            exit 1
            ;;
    esac
}

main "$@"


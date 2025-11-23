"""简单聊天机器人示例"""

import requests
import json

# API 基础 URL
BASE_URL = "http://localhost:8000/api/v1"


def create_chatbot_graph():
    """创建聊天机器人图"""
    graph_definition = {
        "name": "simple_chatbot",
        "state_schema": {
            "messages": "list",
            "user_input": "str",
            "bot_response": "str"
        },
        "nodes": [
            {
                "name": "process_input",
                "function": """
def node_func(state):
    user_input = state.get('user_input', '')
    messages = state.get('messages', [])
    
    # 简单的响应逻辑
    response = f"你说：{user_input}。我收到了！"
    
    messages.append({'role': 'user', 'content': user_input})
    messages.append({'role': 'assistant', 'content': response})
    
    return {
        'bot_response': response,
        'messages': messages
    }
"""
            }
        ],
        "edges": [
            {"source": "START", "target": "process_input"},
            {"source": "process_input", "target": "END"}
        ],
        "conditional_edges": [],
        "entry_point": "process_input",
        "checkpointer": "memory"
    }
    
    response = requests.post(
        f"{BASE_URL}/graphs/",
        json=graph_definition
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ 图创建成功！Graph ID: {result['graph_id']}")
        return result['graph_id']
    else:
        print(f"❌ 创建失败: {response.text}")
        return None


def chat(graph_id: str, message: str, thread_id: str = "user-001"):
    """发送消息"""
    request_data = {
        "graph_id": graph_id,
        "input": {"user_input": message},
        "thread_id": thread_id
    }
    
    response = requests.post(
        f"{BASE_URL}/graphs/invoke",
        json=request_data
    )
    
    if response.status_code == 200:
        result = response.json()
        bot_response = result['output'].get('bot_response', '')
        print(f"🤖 机器人: {bot_response}")
        return result
    else:
        print(f"❌ 请求失败: {response.text}")
        return None


def get_conversation_history(graph_id: str, thread_id: str = "user-001"):
    """获取对话历史"""
    request_data = {
        "graph_id": graph_id,
        "thread_id": thread_id
    }
    
    response = requests.post(
        f"{BASE_URL}/state/get",
        json=request_data
    )
    
    if response.status_code == 200:
        result = response.json()
        messages = result['values'].get('messages', [])
        print("\n📜 对话历史:")
        for msg in messages:
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            print(f"  {role}: {content}")
        return result
    else:
        print(f"❌ 获取历史失败: {response.text}")
        return None


def main():
    print("🚀 简单聊天机器人示例\n")
    
    # 1. 创建图
    print("1️⃣ 创建聊天机器人图...")
    graph_id = create_chatbot_graph()
    
    if not graph_id:
        return
    
    print("\n" + "="*50 + "\n")
    
    # 2. 开始对话
    print("2️⃣ 开始对话...\n")
    
    thread_id = "user-001"
    
    # 第一条消息
    print("👤 用户: 你好")
    chat(graph_id, "你好", thread_id)
    
    print("\n" + "-"*50 + "\n")
    
    # 第二条消息
    print("👤 用户: 今天天气怎么样？")
    chat(graph_id, "今天天气怎么样？", thread_id)
    
    print("\n" + "="*50 + "\n")
    
    # 3. 查看对话历史
    print("3️⃣ 查看对话历史...\n")
    get_conversation_history(graph_id, thread_id)


if __name__ == "__main__":
    main()


"""条件工作流示例"""

import requests
import json

BASE_URL = "http://localhost:8000/api/v1"


def create_conditional_graph():
    """创建带条件分支的图"""
    graph_definition = {
        "name": "conditional_workflow",
        "state_schema": {
            "number": "int",
            "result": "str",
            "is_even": "bool"
        },
        "nodes": [
            {
                "name": "check_number",
                "function": """
def node_func(state):
    number = state.get('number', 0)
    is_even = number % 2 == 0
    return {'is_even': is_even}
"""
            },
            {
                "name": "process_even",
                "function": """
def node_func(state):
    number = state.get('number', 0)
    return {'result': f'{number} 是偶数'}
"""
            },
            {
                "name": "process_odd",
                "function": """
def node_func(state):
    number = state.get('number', 0)
    return {'result': f'{number} 是奇数'}
"""
            }
        ],
        "edges": [
            {"source": "START", "target": "check_number"},
            {"source": "process_even", "target": "END"},
            {"source": "process_odd", "target": "END"}
        ],
        "conditional_edges": [
            {
                "source": "check_number",
                "condition": """
def condition_func(state):
    return 'even' if state.get('is_even', False) else 'odd'
""",
                "mapping": {
                    "even": "process_even",
                    "odd": "process_odd"
                }
            }
        ],
        "entry_point": "check_number",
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


def test_number(graph_id: str, number: int):
    """测试数字"""
    request_data = {
        "graph_id": graph_id,
        "input": {"number": number}
    }
    
    response = requests.post(
        f"{BASE_URL}/graphs/invoke",
        json=request_data
    )
    
    if response.status_code == 200:
        result = response.json()
        output_result = result['output'].get('result', '')
        print(f"  输入: {number} -> 结果: {output_result}")
        return result
    else:
        print(f"  ❌ 请求失败: {response.text}")
        return None


def main():
    print("🔀 条件工作流示例\n")
    
    # 创建图
    print("创建条件工作流图...")
    graph_id = create_conditional_graph()
    
    if not graph_id:
        return
    
    print("\n" + "="*50 + "\n")
    
    # 测试不同的数字
    print("测试不同的数字:\n")
    
    test_numbers = [1, 2, 3, 4, 5, 10, 17, 20]
    
    for num in test_numbers:
        test_number(graph_id, num)


if __name__ == "__main__":
    main()


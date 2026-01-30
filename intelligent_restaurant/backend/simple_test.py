import requests
import json

BASE_URL = "http://localhost:8000"

def test_chat():
    print("=" * 60)
    print("测试智能对话API")
    print("=" * 60)
    
    test_queries = [
        "推荐一道川菜",
        "我想吃辣的菜",
        "营业时间是什么",
        "你好"
    ]
    
    for query in test_queries:
        print(f"\n查询: {query}")
        try:
            response = requests.post(
                f"{BASE_URL}/api/chat",
                json={"query": query, "history": []},
                timeout=30
            )
            result = response.json()
            print(f"类型: {result.get('type', 'unknown')}")
            print(f"响应: {result.get('response', 'no response')[:100]}...")
            if result.get('menu_ids'):
                print(f"菜品ID: {result['menu_ids']}")
        except Exception as e:
            print(f"错误: {e}")

if __name__ == "__main__":
    test_chat()

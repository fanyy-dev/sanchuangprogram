                                                                  import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from agent.assistant import get_assistant

def test_direct():
    assistant = get_assistant()
    
    query = "推荐一道川菜"
    
    print("=" * 60)
    print("直接测试分类器")
    print("=" * 60)
    print(f"查询: {query}")
    
    query_type = assistant._classify_query(query)
    print(f"分类结果: {query_type}")
    
    print("\n" + "=" * 60)
    print("测试完整对话")
    print("=" * 60)
    
    result = assistant.chat(query)
    print(f"类型: {result.get('type', 'unknown')}")
    print(f"响应: {result.get('response', 'no response')[:200]}...")

if __name__ == "__main__":
    test_direct()

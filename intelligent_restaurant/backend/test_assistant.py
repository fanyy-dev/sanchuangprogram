import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from agent.assistant import get_assistant

def test_assistant():
    assistant = get_assistant()

    test_queries = [
        "推荐一道川菜",
        "我想吃辣的菜",
        "营业时间是什么",
        "能不能送到北京市海淀区中关村大街1号",
        "你好",
        "谢谢"
    ]

    print("=" * 60)
    print("智能助手测试")
    print("=" * 60)

    for query in test_queries:
        print(f"\n查询: {query}")
        try:
            result = assistant.chat(query)
            print(f"类型: {result.get('type', 'unknown')}")
            print(f"响应: {result.get('response', 'no response')[:100]}...")
        except Exception as e:
            print(f"错误: {e}")

if __name__ == "__main__":
    test_assistant()

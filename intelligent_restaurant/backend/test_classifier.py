import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

sys.path.append(str(Path(__file__).parent))
load_dotenv()

def test_classifier():
    api_key = os.getenv("DASHSCOPE_API_KEY", "")
    api_base = os.getenv("DASHSCOPE_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1/")
    model = os.getenv("LLM_MODE", "qwen2.5-14b-instruct")

    llm = ChatOpenAI(
        openai_api_key=api_key,
        openai_api_base=api_base,
        model=model,
        temperature=0.3
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", """你是一个智能餐厅助手的查询分类器。请根据用户的问题，判断用户的需求类型，并返回以下类型之一：

1. "menu_recommendation" - 用户想要菜品推荐（如：推荐一道菜、我想吃川菜、不太辣的菜等）
2. "knowledge_query" - 用户询问餐厅知识（如：营业时间、配送政策、餐厅介绍等）
3. "delivery_check" - 用户询问配送范围（如：能不能送到某个地址、配送范围等）
4. "general_chat" - 一般性对话（如：你好、谢谢等）

请只返回类型名称，不要返回其他内容。"""),
        ("user", "用户问题：{query}")
    ])

    chain = prompt | llm | StrOutputParser()

    test_queries = [
        "推荐一道川菜",
        "我想吃辣的菜",
        "营业时间是什么",
        "能不能送到北京市海淀区中关村大街1号",
        "你好",
        "谢谢",
        "有什么素食推荐吗",
        "餐厅有什么特色"
    ]

    print("=" * 60)
    print("查询分类器测试")
    print("=" * 60)

    for query in test_queries:
        result = chain.invoke({"query": query}).strip().lower()
        print(f"\n查询: {query}")
        print(f"分类结果: {result}")
        print(f"原始结果: {repr(result)}")

if __name__ == "__main__":
    test_classifier()

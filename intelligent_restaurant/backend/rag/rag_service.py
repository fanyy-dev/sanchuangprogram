from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import List, Dict, Any
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.append(str(Path(__file__).parent.parent))
from tools.rag_tool import get_rag_manager

load_dotenv()


class RAGService:
    def __init__(self):
        self.rag_manager = get_rag_manager()
        self.llm = self._init_llm()

    def _init_llm(self):
        api_key = os.getenv("DASHSCOPE_API_KEY", "")
        api_base = os.getenv("DASHSCOPE_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1/")
        model = os.getenv("LLM_MODE", "qwen2.5-14b-instruct")

        return ChatOpenAI(
            openai_api_key=api_key,
            openai_api_base=api_base,
            model=model,
            temperature=0.7
        )

    def retrieve_knowledge(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        return self.rag_manager.retrieve(query, top_k)

    def generate_response(
        self,
        query: str,
        retrieved_docs: List[Dict[str, Any]],
        context: str = ""
    ) -> str:
        if not retrieved_docs:
            context = "抱歉，我没有找到相关的知识库信息。"
        else:
            context_parts = []
            for i, doc in enumerate(retrieved_docs, 1):
                context_parts.append(f"[文档{i}] {doc['content']}")

            context = "\n\n".join(context_parts)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的餐厅智能助手，能够根据知识库信息回答用户关于餐厅的问题。

请根据以下知识库信息回答用户的问题，如果知识库中没有相关信息，请诚实地告诉用户你不知道。

知识库信息：
{context}"""),
            ("user", "用户问题：{query}")
        ])

        chain = prompt | self.llm | StrOutputParser()

        response = chain.invoke({
            "context": context,
            "query": query
        })

        return response

    def chat(self, query: str) -> Dict[str, Any]:
        retrieved_docs = self.retrieve_knowledge(query)

        response = self.generate_response(query, retrieved_docs)

        return {
            "response": response,
            "retrieved_docs": retrieved_docs,
            "source_count": len(retrieved_docs)
        }


def get_rag_service() -> RAGService:
    return RAGService()

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from typing import List, Dict, Any, Optional
import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.append(str(Path(__file__).parent.parent))
from tools.db_tool import get_menu_items, search_menu_items
from tools.pinecone_tool import search_similar_dishes
from tools.amap_tool import get_delivery_checker
from rag.rag_service import get_rag_service

load_dotenv()


class RestaurantAssistant:
    def __init__(self):
        self.llm = self._init_llm()
        self.json_parser = JsonOutputParser()
        self.rag_service = get_rag_service()

    def _init_llm(self):
        api_key = os.getenv("DASHSCOPE_API_KEY", "")
        api_base = os.getenv("DASHSCOPE_API_BASE", "https://dashscope.aliyuncs.com/compatible-mode/v1/")
        model = os.getenv("LLM_MODE", "qwen2.5-14b-instruct")

        return ChatOpenAI(
            openai_api_key=api_key,
            openai_api_base=api_base,
            model=model,
            temperature=0.3
        )

    def _classify_query(self, query: str) -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个智能餐厅助手的查询分类器。请根据用户的问题，判断用户的需求类型，并返回以下类型之一：

1. "menu_recommendation" - 用户想要菜品推荐（如：推荐一道菜、我想吃川菜、不太辣的菜等）
2. "knowledge_query" - 用户询问餐厅知识（如：营业时间、配送政策、餐厅介绍等）
3. "delivery_check" - 用户询问配送范围（如：能不能送到某个地址、配送范围等）
4. "general_chat" - 一般性对话（如：你好、谢谢等）

请只返回类型名称，不要返回其他内容。"""),
            ("user", "用户问题：{query}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({"query": query}).strip().lower()

        result = result.replace('"', '').replace("'", "")

        type_mapping = {
            "menu_recommendation": "menu_recommendation",
            "knowledge_query": "knowledge_query",
            "delivery_check": "delivery_check",
            "general_chat": "general_chat"
        }

        return type_mapping.get(result, "general_chat")

    def _handle_menu_recommendation(self, query: str) -> Dict[str, Any]:
        try:
            similar_dishes = search_similar_dishes(query, top_k=5)
        except Exception as e:
            print(f"向量搜索失败，使用数据库搜索: {e}")
            similar_dishes = search_menu_items()

        if not similar_dishes:
            return {
                "type": "menu_recommendation",
                "response": "抱歉，没有找到符合您需求的菜品。",
                "menu_ids": [],
                "recommendation": ""
            }

        menu_ids = [dish["id"] for dish in similar_dishes]

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的餐厅点餐助手。根据用户的需求和相似菜品信息，为用户推荐菜品。

相似菜品信息：
{dishes_info}

请根据用户的需求，从这些菜品中选择最合适的，并给出推荐理由。推荐时请：
1. 说明推荐理由
2. 介绍菜品特点
3. 给出价格信息

请以自然、友好的方式回答。"""),
            ("user", "用户需求：{query}")
        ])

        dishes_info = "\n".join([
    f"- {dish['dish_name']}（{dish['category']}，价格：¥{dish['price']}，{{dish.get('flavor', '')}}）"
            for dish in similar_dishes
        ])

        chain = prompt | self.llm | StrOutputParser()
        recommendation = chain.invoke({
            "query": query,
            "dishes_info": dishes_info
        })

        return {
            "type": "menu_recommendation",
            "response": recommendation,
            "menu_ids": menu_ids,
            "recommendation": recommendation
        }

    def _handle_knowledge_query(self, query: str) -> Dict[str, Any]:
        result = self.rag_service.chat(query)

        return {
            "type": "knowledge_query",
            "response": result["response"],
            "retrieved_docs": result["retrieved_docs"],
            "source_count": result["source_count"]
        }

    def _handle_delivery_check(self, query: str) -> Dict[str, Any]:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个地址提取助手。请从用户的提问中提取出具体的地址信息。

如果用户提到了具体地址，请只返回地址，不要返回其他内容。
如果用户没有提到具体地址，请返回"无地址"。"""),
            ("user", "用户提问：{query}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        address = chain.invoke({"query": query}).strip()

        if "无地址" in address or not address:
            return {
                "type": "delivery_check",
                "response": "请提供具体的配送地址，我将为您查询是否在配送范围内。",
                "in_range": None,
                "address": ""
            }

        checker = get_delivery_checker()
        result = checker.check_delivery_range(address)

        if result["in_range"]:
            response = f"好消息！地址【{result['formatted_address']}】在我们的配送范围内。\n" \
                      f"距离：{result['distance']:.2f}公里\n" \
                      f"预计送达时间：{result['duration'] // 60}分钟"
        else:
            response = f"很抱歉，地址【{result['formatted_address']}】不在我们的配送范围内。\n" \
                      f"当前距离：{result['distance']:.2f}公里\n" \
                      f"配送范围：{result['distance'] / 1000:.1f}公里"

        return {
            "type": "delivery_check",
            "response": response,
            "in_range": result["in_range"],
            "address": result["formatted_address"],
            "distance": result["distance"],
            "duration": result["duration"]
        }

    def _handle_general_chat(self, query: str) -> Dict[str, Any]:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个友好、专业的餐厅助手。请以自然、礼貌的方式回应用户。

你可以：
- 问候用户
- 回答简单的问题
- 引导用户使用点餐功能
- 提供餐厅基本信息

请保持友好和专业的态度。"""),
            ("user", "{query}")
        ])

        chain = prompt | self.llm | StrOutputParser()
        response = chain.invoke({"query": query})

        return {
            "type": "general_chat",
            "response": response
        }

    def chat(self, query: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        query_type = self._classify_query(query)

        if query_type == "menu_recommendation":
            return self._handle_menu_recommendation(query)
        elif query_type == "knowledge_query":
            return self._handle_knowledge_query(query)
        elif query_type == "delivery_check":
            return self._handle_delivery_check(query)
        else:
            return self._handle_general_chat(query)


def get_assistant() -> RestaurantAssistant:
    return RestaurantAssistant()

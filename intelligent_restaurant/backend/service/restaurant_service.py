from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from agent.assistant import get_assistant
from tools.db_tool import get_menu_items, search_menu_items
from tools.amap_tool import get_delivery_checker
from tools.pinecone_tool import sync_menu_to_pinecone
from rag.rag_service import get_rag_service


class RestaurantService:
    def __init__(self):
        self.assistant = get_assistant()
        self.rag_service = get_rag_service()

    def smart_chat(self, query: str, history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        return self.assistant.chat(query, history)

    def get_menu_list(self) -> List[Dict[str, Any]]:
        return get_menu_items()

    def search_menu(
        self,
        category: Optional[str] = None,
        spice_level: Optional[int] = None,
        is_vegetarian: Optional[bool] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        return search_menu_items(category, spice_level, is_vegetarian, min_price, max_price)

    def check_delivery(self, address: str, travel_mode: Optional[int] = None) -> Dict[str, Any]:
        checker = get_delivery_checker()
        return checker.check_delivery_range(address, travel_mode)

    def rag_query(self, query: str) -> Dict[str, Any]:
        return self.rag_service.chat(query)

    def sync_menu_vectors(self) -> Dict[str, Any]:
        try:
            count = sync_menu_to_pinecone()
            return {
                "success": True,
                "message": f"成功同步 {count} 道菜品到向量数据库",
                "count": count
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"同步失败: {str(e)}",
                "count": 0
            }


def get_restaurant_service() -> RestaurantService:
    return RestaurantService()

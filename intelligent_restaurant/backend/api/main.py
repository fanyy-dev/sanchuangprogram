from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

sys.path.append(str(Path(__file__).parent.parent))
from service.restaurant_service import get_restaurant_service

load_dotenv()

app = FastAPI(
    title="智能餐厅管理系统 API",
    description="整合RAG和智能体技术的智能餐厅管理系统",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = get_restaurant_service()


@app.get("/")
def hello_world():
    return {
        "message": "欢迎使用智能餐厅管理系统",
        "version": "1.0.0",
        "features": [
            "智能对话（整合RAG和智能体）",
            "菜品推荐",
            "配送范围查询",
            "知识库问答",
            "菜单管理"
        ]
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    type: str
    response: str
    menu_ids: Optional[List[int]] = None
    recommendation: Optional[str] = None
    in_range: Optional[bool] = None
    address: Optional[str] = None
    distance: Optional[float] = None
    duration: Optional[int] = None
    retrieved_docs: Optional[List[Dict[str, Any]]] = None
    source_count: Optional[int] = None


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        result = service.smart_chat(request.query, request.history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class DeliveryRequest(BaseModel):
    address: str
    travel_mode: Optional[int] = None


class DeliveryResponse(BaseModel):
    success: bool
    in_range: bool
    message: str
    distance: float
    duration: int
    formatted_address: str


@app.post("/api/delivery", response_model=DeliveryResponse)
async def delivery_endpoint(request: DeliveryRequest):
    try:
        result = service.check_delivery(request.address, request.travel_mode)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class MenuListResponse(BaseModel):
    success: bool
    menu_items: List[Dict[str, Any]]
    count: int
    message: str


@app.get("/api/menu/list", response_model=MenuListResponse)
async def menu_list_endpoint():
    try:
        menu_items = service.get_menu_list()
        if not menu_items:
            return MenuListResponse(
                success=False,
                menu_items=[],
                count=0,
                message="暂无菜品数据"
            )
        return MenuListResponse(
            success=True,
            menu_items=menu_items,
            count=len(menu_items),
            message=f"成功查询到 {len(menu_items)} 道菜品"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class MenuSearchRequest(BaseModel):
    category: Optional[str] = None
    spice_level: Optional[int] = None
    is_vegetarian: Optional[bool] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None


@app.post("/api/menu/search", response_model=MenuListResponse)
async def menu_search_endpoint(request: MenuSearchRequest):
    try:
        menu_items = service.search_menu(
            category=request.category,
            spice_level=request.spice_level,
            is_vegetarian=request.is_vegetarian,
            min_price=request.min_price,
            max_price=request.max_price
        )
        return MenuListResponse(
            success=True,
            menu_items=menu_items,
            count=len(menu_items),
            message=f"搜索到 {len(menu_items)} 道菜品"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class RAGQueryRequest(BaseModel):
    query: str


class RAGQueryResponse(BaseModel):
    response: str
    retrieved_docs: List[Dict[str, Any]]
    source_count: int


@app.post("/api/rag/query", response_model=RAGQueryResponse)
async def rag_query_endpoint(request: RAGQueryRequest):
    try:
        result = service.rag_query(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class SyncVectorsResponse(BaseModel):
    success: bool
    message: str
    count: int


@app.post("/api/menu/sync-vectors", response_model=SyncVectorsResponse)
async def sync_vectors_endpoint():
    try:
        result = service.sync_menu_vectors()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run(app, host=host, port=port)

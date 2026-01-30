from pinecone import Pinecone, ServerlessSpec
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv
from dashscope import TextEmbedding

load_dotenv()


class PineconeManager:
    _instance = None
    _index = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._index is None:
            api_key = os.getenv("PINECONE_API_KEY", "")
            environment = os.getenv("PINECONE_ENV", "us-east-1")
            index_name = os.getenv("PINECONE_INDEX_NAME", "restaurant-menu")

            pc = Pinecone(api_key=api_key)

            if index_name not in [index.name for index in pc.list_indexes()]:
                pc.create_index(
                    name=index_name,
                    dimension=1536,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region=environment
                    )
                )

            self._index = pc.Index(index_name)
            self.index_name = index_name

    def get_index(self):
        return self._index

    def delete_index_data(self):
        try:
            self._index.delete(delete_all=True)
            return True
        except Exception as e:
            print(f"删除数据失败: {e}")
            return False


def get_embedding(text: str) -> List[float]:
    api_key = os.getenv("DASHSCOPE_API_KEY", "")
    resp = TextEmbedding.call(
        model=TextEmbedding.Models.text_embedding_v3,
        input=text,
        api_key=api_key
    )

    if resp.status_code == 200:
        return resp.output["embeddings"][0]["embedding"]
    else:
        raise Exception(f"嵌入生成失败: {resp.message}")


def sync_menu_to_pinecone():
    from db_tool import get_menu_items_for_embedding

    manager = PineconeManager()
    index = manager.get_index()

    menu_items = get_menu_items_for_embedding()

    vectors = []
    for item in menu_items:
        text = f"{item['dish_name']} {item['description']} {item['category']} {item['flavor'] or ''} {item['main_ingredients'] or ''}"

        try:
            embedding = get_embedding(text)
            vectors.append({
                "id": str(item["id"]),
                "values": embedding,
                "metadata": {
                    "dish_name": item["dish_name"],
                    "price": float(item["price"]),
                    "category": item["category"],
                    "spice_level": item["spice_level"],
                    "flavor": item["flavor"] or "",
                    "is_vegetarian": bool(item["is_vegetarian"])
                }
            })
        except Exception as e:
            print(f"生成嵌入失败: {item['dish_name']}, 错误: {e}")
            continue

    if vectors:
        index.upsert(vectors=vectors)
        return len(vectors)
    return 0


def search_similar_dishes(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    manager = PineconeManager()
    index = manager.get_index()

    try:
        query_embedding = get_embedding(query)

        results = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )

        dishes = []
        for match in results["matches"]:
            dishes.append({
                "id": int(match["id"]),
                "score": match["score"],
                **match["metadata"]
            })

        return dishes
    except Exception as e:
        print(f"搜索失败: {e}")
        return []

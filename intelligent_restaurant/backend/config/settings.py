from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    amap_api_key: str
    merchant_longitude: float
    merchant_latitude: float
    delivery_radius: int
    default_path_mode: int

    dashscope_api_key: str
    dashscope_api_base: str
    llm_mode: str

    pinecone_api_key: str
    pinecone_env: str
    pinecone_index_name: str

    chroma_persist_dir: str

    embedding_model: str
    reranker_model: str

    mysql_host: str
    mysql_port: int
    mysql_user_name: str
    mysql_user_password: str
    mysql_db_name: str

    chunk_size: int
    chunk_overlap: int
    top_k_retrieval: int
    top_k_rerank: int

    api_host: str
    api_port: int

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

from langchain_community.document_loaders import PyPDFLoader, TextLoader, UnstructuredWordDocumentLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv
import shutil

load_dotenv()


class RAGManager:
    _instance = None
    _vectorstore = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._vectorstore is None:
            persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./backend/rag/chroma_db")
            embedding_model = os.getenv("EMBEDDING_MODEL", "BAAI/bge-base-zh-v1.5")

            embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )

            if os.path.exists(persist_dir):
                self._vectorstore = Chroma(
                    persist_directory=persist_dir,
                    embedding_function=embeddings
                )
            else:
                self._vectorstore = Chroma(
                    embedding_function=embeddings,
                    persist_directory=persist_dir
                )

    def get_vectorstore(self):
        return self._vectorstore

    def load_documents(self, knowledge_base_path: str) -> List[Any]:
        documents = []

        if not os.path.exists(knowledge_base_path):
            print(f"知识库路径不存在: {knowledge_base_path}")
            return documents

        for filename in os.listdir(knowledge_base_path):
            filepath = os.path.join(knowledge_base_path, filename)

            if filename.endswith('.pdf'):
                loader = PyPDFLoader(filepath)
                documents.extend(loader.load())
            elif filename.endswith('.txt'):
                loader = TextLoader(filepath, encoding='utf-8')
                documents.extend(loader.load())
            elif filename.endswith(('.docx', '.doc')):
                loader = UnstructuredWordDocumentLoader(filepath)
                documents.extend(loader.load())

        return documents

    def build_knowledge_base(self, knowledge_base_path: str):
        documents = self.load_documents(knowledge_base_path)

        if not documents:
            print("没有加载到任何文档")
            return 0

        chunk_size = int(os.getenv("CHUNK_SIZE", "500"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "50"))

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""]
        )

        chunks = text_splitter.split_documents(documents)

        if chunks:
            self._vectorstore.add_documents(chunks)
            self._vectorstore.persist()
            return len(chunks)

        return 0

    def retrieve(self, query: str, top_k: Optional[int] = None) -> List[Dict[str, Any]]:
        if top_k is None:
            top_k = int(os.getenv("TOP_K_RETRIEVAL", "5"))

        results = self._vectorstore.similarity_search_with_score(query, k=top_k)

        retrieved_docs = []
        for doc, score in results:
            retrieved_docs.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score)
            })

        return retrieved_docs

    def clear_knowledge_base(self):
        persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./backend/rag/chroma_db")
        if os.path.exists(persist_dir):
            shutil.rmtree(persist_dir)

        embedding_model = os.getenv("EMBEDDING_MODEL", "BAAI/bge-base-zh-v1.5")
        embeddings = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        self._vectorstore = Chroma(
            embedding_function=embeddings,
            persist_directory=persist_dir
        )


def get_rag_manager() -> RAGManager:
    return RAGManager()

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from ..models import KnowledgeBase, Document
from ..core.config import settings
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor


# 简单的内存向量存储
class SimpleVectorStore:
    def __init__(self):
        self.documents = {}
        self.chunks = {}

    def add_documents(self, collection_id: str, documents: List[Dict[str, Any]]):
        if collection_id not in self.chunks:
            self.chunks[collection_id] = []
        self.chunks[collection_id].extend(documents)

    def search(self, collection_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if collection_id not in self.chunks:
            return []

        # 简单的关键词匹配搜索
        query_words = set(query.lower().split())
        results = []

        for chunk in self.chunks[collection_id]:
            content_words = set(chunk.get("content", "").lower().split())
            overlap = len(query_words & content_words)
            if overlap > 0:
                score = overlap / len(query_words) if query_words else 0
                results.append({
                    "content": chunk.get("content", ""),
                    "score": score,
                    "metadata": chunk.get("metadata", {})
                })

        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def delete_collection(self, collection_id: str):
        if collection_id in self.chunks:
            del self.chunks[collection_id]
        if collection_id in self.documents:
            del self.documents[collection_id]


class KnowledgeService:
    def __init__(self, db: Session):
        self.db = db
        self.vector_store = SimpleVectorStore()

    def create_knowledge_base(self, name: str, description: str, user_id: str,
                             chunk_size: int = 500, chunk_overlap: int = 50) -> KnowledgeBase:
        kb = KnowledgeBase(
            name=name,
            description=description,
            owner_id=user_id,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.db.add(kb)
        self.db.commit()
        self.db.refresh(kb)
        return kb

    def get_knowledge_base(self, kb_id: str) -> Optional[KnowledgeBase]:
        return self.db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()

    def get_user_knowledge_bases(self, user_id: str) -> List[KnowledgeBase]:
        return self.db.query(KnowledgeBase).filter(KnowledgeBase.owner_id == user_id).all()

    def delete_knowledge_base(self, kb_id: str) -> bool:
        kb = self.get_knowledge_base(kb_id)
        if not kb:
            return False

        # 删除向量存储
        self.vector_store.delete_collection(kb_id)

        self.db.delete(kb)
        self.db.commit()
        return True

    async def add_document(self, kb_id: str, file_path: str, filename: str,
                          file_type: str, file_size: int) -> Document:
        kb = self.get_knowledge_base(kb_id)
        if not kb:
            raise ValueError("知识库不存在")

        document = Document(
            knowledge_base_id=kb_id,
            filename=filename,
            file_type=file_type,
            file_size=file_size,
            status="processing"
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        try:
            # 提取文本
            content = await self._extract_text(file_path, file_type)

            # 简单分块
            chunks = self._simple_chunk(content, kb.chunk_size, kb.chunk_overlap)

            # 存储到向量数据库
            chunk_docs = [
                {
                    "content": chunk,
                    "metadata": {
                        "source": filename,
                        "document_id": document.id,
                        "chunk_index": i
                    }
                }
                for i, chunk in enumerate(chunks)
            ]
            self.vector_store.add_documents(kb_id, chunk_docs)

            # 更新文档状态
            document.content = content
            document.chunks_count = len(chunks)
            document.status = "completed"
            self.db.commit()

        except Exception as e:
            document.status = "failed"
            self.db.commit()
            raise e

        return document

    def _simple_chunk(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """简单的文本分块"""
        chunks = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap
        return chunks

    async def _extract_text(self, file_path: str, file_type: str) -> str:
        """从文件中提取文本"""
        try:
            if file_type == "txt" or file_type == "md":
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                # 对于其他格式，返回提示信息
                return f"[文档: {file_path}] - 此格式需要额外依赖支持，当前仅支持txt和md格式"
        except Exception as e:
            raise Exception(f"文件读取失败: {str(e)}")

    def search(self, kb_id: str, query: str, top_k: int = 5,
               score_threshold: float = 0.0) -> List[Dict[str, Any]]:
        """搜索知识库"""
        results = self.vector_store.search(kb_id, query, top_k)

        # 过滤低分结果
        if score_threshold > 0:
            results = [r for r in results if r["score"] >= score_threshold]

        return results

    def get_documents(self, kb_id: str) -> List[Document]:
        return self.db.query(Document).filter(Document.knowledge_base_id == kb_id).all()

    def delete_document(self, document_id: str) -> bool:
        document = self.db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return False

        self.db.delete(document)
        self.db.commit()
        return True

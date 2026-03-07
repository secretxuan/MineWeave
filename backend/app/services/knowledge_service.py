from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from ..models import KnowledgeBase, Document
from ..core.config import settings
import os
import asyncio
import json
import re


class SimpleVectorStore:
    """简单的内存向量存储 - 使用 TF-IDF 风格的关键词搜索"""

    def __init__(self):
        self.documents = {}  # {collection_id: [docs]}
        self.index = {}  # {collection_id: {word: [doc_indices]}}

    def _tokenize(self, text: str) -> List[str]:
        """简单的分词"""
        # 移除标点符号，转小写，按空格和中文分词
        text = text.lower()
        # 中文分词（简单按字符）
        words = []
        current_word = ""
        for char in text:
            if '\u4e00' <= char <= '\u9fff':  # 中文字符
                if current_word:
                    words.append(current_word)
                    current_word = ""
                words.append(char)
            elif char.isalnum():
                current_word += char
            else:
                if current_word:
                    words.append(current_word)
                    current_word = ""
        if current_word:
            words.append(current_word)
        return words

    def add_documents(self, collection_id: str, documents: List[Dict[str, Any]]):
        """添加文档到集合"""
        if collection_id not in self.documents:
            self.documents[collection_id] = []
            self.index[collection_id] = {}

        start_idx = len(self.documents[collection_id])

        for i, doc in enumerate(documents):
            doc_idx = start_idx + i
            self.documents[collection_id].append(doc)

            # 建立倒排索引
            content = doc.get("content", "")
            words = set(self._tokenize(content))
            for word in words:
                if word not in self.index[collection_id]:
                    self.index[collection_id][word] = []
                self.index[collection_id][word].append(doc_idx)

    def search(self, collection_id: str, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """搜索文档"""
        if collection_id not in self.documents:
            return []

        docs = self.documents[collection_id]
        if not docs:
            return []

        # 分词查询
        query_words = set(self._tokenize(query))

        # 计算每个文档的得分
        scores = {}
        for word in query_words:
            if word in self.index.get(collection_id, {}):
                for doc_idx in self.index[collection_id][word]:
                    scores[doc_idx] = scores.get(doc_idx, 0) + 1

        # 按得分排序
        sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # 返回结果
        results = []
        for doc_idx, score in sorted_docs[:top_k]:
            doc = docs[doc_idx]
            results.append({
                "content": doc.get("content", ""),
                "score": score / len(query_words) if query_words else 0,
                "metadata": doc.get("metadata", {})
            })

        return results

    def delete_collection(self, collection_id: str):
        """删除集合"""
        if collection_id in self.documents:
            del self.documents[collection_id]
        if collection_id in self.index:
            del self.index[collection_id]


class KnowledgeService:
    """知识库服务"""

    # 类级别共享的向量存储
    _vector_store = None
    _initialized = False

    @classmethod
    def get_vector_store(cls):
        """获取共享的向量存储实例"""
        if cls._vector_store is None:
            cls._vector_store = SimpleVectorStore()
        if not cls._initialized:
            cls._load_from_disk()
            cls._initialized = True
        return cls._vector_store

    @classmethod
    def _load_from_disk(cls):
        """从磁盘加载已保存的向量数据"""
        data_path = os.path.join(os.path.dirname(__file__), "../../data/knowledge")
        index_file = os.path.join(data_path, "index.json")

        if os.path.exists(index_file):
            try:
                with open(index_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    cls._vector_store.documents = data.get("documents", {})
                    cls._vector_store.index = data.get("index", {})
                print(f"知识库索引加载成功，共 {len(cls._vector_store.documents)} 个集合")
            except Exception as e:
                print(f"加载知识库索引失败: {e}")

    def _save_to_disk(self):
        """保存向量数据到磁盘"""
        data_path = os.path.join(os.path.dirname(__file__), "../../data/knowledge")
        os.makedirs(data_path, exist_ok=True)
        index_file = os.path.join(data_path, "index.json")

        try:
            with open(index_file, 'w', encoding='utf-8') as f:
                json.dump({
                    "documents": self.get_vector_store().documents,
                    "index": self.get_vector_store().index
                }, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存知识库索引失败: {e}")

    def __init__(self, db: Session):
        self.db = db
        self.vector_store = self.get_vector_store()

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
        self._save_to_disk()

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

            # 分块
            chunks = self._smart_chunk(content, kb.chunk_size, kb.chunk_overlap)

            # 存储到向量存储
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
            self._save_to_disk()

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

    def _smart_chunk(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """智能文本分块 - 按段落分割"""
        # 首先按段落分割
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # 如果当前块加上新段落不超过大小限制，则添加
            if len(current_chunk) + len(para) + 2 <= chunk_size:
                if current_chunk:
                    current_chunk += "\n\n" + para
                else:
                    current_chunk = para
            else:
                # 保存当前块
                if current_chunk:
                    chunks.append(current_chunk)

                # 如果段落本身超过大小限制，需要进一步分割
                if len(para) > chunk_size:
                    # 按句子分割
                    sentences = re.split(r'[。！？\n]', para)
                    for sentence in sentences:
                        sentence = sentence.strip()
                        if not sentence:
                            continue
                        if len(sentence) > chunk_size:
                            # 强制分割
                            for i in range(0, len(sentence), chunk_size - overlap):
                                chunks.append(sentence[i:i + chunk_size])
                        elif len(current_chunk) + len(sentence) + 1 <= chunk_size:
                            current_chunk = sentence if not current_chunk else current_chunk + sentence
                        else:
                            if current_chunk:
                                chunks.append(current_chunk)
                            current_chunk = sentence
                else:
                    current_chunk = para

        # 添加最后一块
        if current_chunk:
            chunks.append(current_chunk)

        return chunks if chunks else [text[:chunk_size]] if text else []

    async def _extract_text(self, file_path: str, file_type: str) -> str:
        """从文件中提取文本"""
        try:
            if file_type in ["txt", "md"]:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return f.read()
            elif file_type == "pdf":
                from pypdf import PdfReader
                reader = PdfReader(file_path)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            elif file_type in ["docx", "doc"]:
                from docx import Document as DocxDocument
                doc = DocxDocument(file_path)
                text = ""
                for para in doc.paragraphs:
                    text += para.text + "\n"
                return text
            else:
                return f"[文档: {file_path}] - 此格式暂不支持"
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

        # 注意：简单向量存储不支持精确删除单个文档的 chunks
        # 这里只删除数据库记录

        self.db.delete(document)
        self.db.commit()
        return True

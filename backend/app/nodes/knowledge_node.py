from .base import BaseNode
from typing import Dict, Any
from ..services.knowledge_service import KnowledgeService


class KnowledgeNode(BaseNode):
    """知识库检索节点"""

    node_type = "knowledge"
    category = "ai"

    def __init__(self, node_id: str, config: Dict[str, Any], db=None):
        super().__init__(node_id, config)
        self.db = db

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config

        # 获取配置
        knowledge_base_id = config.get("knowledge_base_id")
        query = self.render_template(config.get("query", ""), context)
        top_k = int(config.get("top_k", 5))
        score_threshold = float(config.get("score_threshold", 0.0))

        if not knowledge_base_id:
            return {
                "results": [],
                "error": "未指定知识库",
                "success": False
            }

        if not query:
            return {
                "results": [],
                "error": "查询内容为空",
                "success": False
            }

        try:
            # 搜索知识库
            knowledge_service = KnowledgeService(self.db)
            results = knowledge_service.search(
                kb_id=knowledge_base_id,
                query=query,
                top_k=top_k,
                score_threshold=score_threshold
            )

            # 格式化结果为文本
            context_text = "\n\n".join([
                f"[文档片段 {i+1}] (相关度: {r['score']:.2f})\n{r['content']}"
                for i, r in enumerate(results)
            ])

            return {
                "results": results,
                "context": context_text,
                "count": len(results),
                "success": True
            }
        except Exception as e:
            return {
                "results": [],
                "error": str(e),
                "success": False
            }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "results": {"type": "array", "description": "检索结果列表"},
            "context": {"type": "string", "description": "格式化的上下文文本"},
            "count": {"type": "number", "description": "结果数量"}
        }

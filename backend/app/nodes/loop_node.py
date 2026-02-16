from .base import BaseNode
from typing import Dict, Any, List


class LoopNode(BaseNode):
    """循环节点"""

    node_type = "loop"
    category = "flow"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config

        # 获取要循环的数据
        items_path = config.get("items")
        items = self.resolve_value(items_path, context)

        if not items:
            # 如果items_path是直接的数组路径
            items = self._get_nested_value(context, items_path.replace("{{", "").replace("}}", "").strip())

        if not isinstance(items, list):
            items = [items] if items else []

        item_var = config.get("item_variable", "item")
        index_var = config.get("index_variable", "index")

        return {
            "items": items,
            "count": len(items),
            "item_variable": item_var,
            "index_variable": index_var,
            "success": True
        }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "items": {"type": "array", "description": "要循环的数组"},
            "count": {"type": "number", "description": "数组长度"}
        }

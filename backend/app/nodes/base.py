from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio


class BaseNode(ABC):
    """工作流节点基类"""

    node_type: str = "base"
    category: str = "basic"

    def __init__(self, node_id: str, config: Dict[str, Any]):
        self.node_id = node_id
        self.config = config

    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """执行节点逻辑"""
        pass

    def validate(self) -> bool:
        """验证节点配置"""
        return True

    def get_output_schema(self) -> Dict[str, Any]:
        """获取输出schema"""
        return {}

    def render_template(self, template: str, variables: Dict[str, Any]) -> str:
        """渲染模板字符串"""
        if not template:
            return ""
        result = template
        for key, value in variables.items():
            # 支持 {{variable}} 语法
            placeholder = "{{" + key + "}}"
            result = result.replace(placeholder, str(value) if value is not None else "")
        return result

    def resolve_value(self, value: Any, context: Dict[str, Any]) -> Any:
        """解析值，支持变量引用"""
        if isinstance(value, str):
            # 检查是否是变量引用 {{node_id.field}}
            if value.startswith("{{") and value.endswith("}}"):
                var_path = value[2:-2].strip()
                return self._get_nested_value(context, var_path)
            # 渲染模板
            return self.render_template(value, context)
        return value

    def _get_nested_value(self, data: Dict[str, Any], path: str) -> Any:
        """获取嵌套值"""
        keys = path.split(".")
        value = data
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        return value

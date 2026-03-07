from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import asyncio
import re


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
        """渲染模板字符串，支持 {{variable}} 和 {{node.field}} 嵌套路径"""
        if not template:
            return ""

        result = template

        # 找到所有 {{...}} 模式
        pattern = r'\{\{([^}]+)\}\}'

        def replace_match(match):
            var_path = match.group(1).strip()
            value = self._get_nested_value(variables, var_path)
            if value is None:
                # 如果找不到，保留原始占位符
                return match.group(0)
            if isinstance(value, (dict, list)):
                import json
                return json.dumps(value, ensure_ascii=False)
            return str(value)

        result = re.sub(pattern, replace_match, result)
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
        """获取嵌套值，支持 array[index] 语法"""
        keys = path.split(".")
        value = data
        for key in keys:
            if value is None:
                return None

            # 支持 array[index] 语法
            if '[' in key and key.endswith(']'):
                base_key = key.split('[')[0]
                index = int(key.split('[')[1].rstrip(']'))
                if isinstance(value, dict) and base_key in value:
                    value = value[base_key]
                    if isinstance(value, list) and 0 <= index < len(value):
                        value = value[index]
                    else:
                        return None
                else:
                    return None
            elif isinstance(value, dict) and key in value:
                value = value[key]
            elif isinstance(value, list) and key.isdigit():
                # 数字键用于数组索引
                idx = int(key)
                if 0 <= idx < len(value):
                    value = value[idx]
                else:
                    return None
            else:
                return None
        return value

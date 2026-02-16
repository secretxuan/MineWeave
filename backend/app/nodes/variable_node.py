from .base import BaseNode
from typing import Dict, Any
import copy


class VariableNode(BaseNode):
    """变量设置节点"""

    node_type = "variable"
    category = "basic"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        variables = config.get("variables", [])
        output_vars = config.get("output", {})

        result = {"success": True}

        # 设置变量
        for var in variables:
            var_name = var.get("name")
            var_value = var.get("value")
            var_type = var.get("type", "string")

            # 解析值
            resolved_value = self.resolve_value(var_value, context)

            # 类型转换
            if var_type == "number":
                try:
                    resolved_value = float(resolved_value) if resolved_value else 0
                except (ValueError, TypeError):
                    resolved_value = 0
            elif var_type == "boolean":
                resolved_value = str(resolved_value).lower() in ("true", "1", "yes")
            elif var_type == "json":
                import json
                try:
                    resolved_value = json.loads(resolved_value) if isinstance(resolved_value, str) else resolved_value
                except (json.JSONDecodeError, TypeError):
                    resolved_value = {}

            result[var_name] = resolved_value

        # 处理输出变量
        for key, value in output_vars.items():
            result[key] = self.resolve_value(value, context)

        return result

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "variables": {"type": "object", "description": "设置的变量"}
        }

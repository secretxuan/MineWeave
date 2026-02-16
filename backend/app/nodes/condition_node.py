from .base import BaseNode
from typing import Dict, Any, List


class ConditionNode(BaseNode):
    """条件分支节点"""

    node_type = "condition"
    category = "flow"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        conditions: List[Dict[str, Any]] = config.get("conditions", [])

        for condition in conditions:
            if self._evaluate_condition(condition, context):
                return {
                    "branch": condition.get("branch", "default"),
                    "matched": True,
                    "condition": condition.get("expression", ""),
                    "success": True
                }

        # 没有匹配的条件，使用默认分支
        return {
            "branch": "default",
            "matched": False,
            "success": True
        }

    def _evaluate_condition(self, condition: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """评估条件表达式"""
        expression = condition.get("expression", "")
        variable = condition.get("variable")
        operator = condition.get("operator", "==")
        value = condition.get("value")

        if variable:
            # 基于变量的条件判断
            var_value = self._get_nested_value(context, variable)

            if operator == "==":
                return str(var_value) == str(value)
            elif operator == "!=":
                return str(var_value) != str(value)
            elif operator == ">":
                return float(var_value) > float(value) if var_value else False
            elif operator == "<":
                return float(var_value) < float(value) if var_value else False
            elif operator == ">=":
                return float(var_value) >= float(value) if var_value else False
            elif operator == "<=":
                return float(var_value) <= float(value) if var_value else False
            elif operator == "contains":
                return str(value) in str(var_value) if var_value else False
            elif operator == "not_contains":
                return str(value) not in str(var_value) if var_value else False
            elif operator == "is_empty":
                return not var_value
            elif operator == "is_not_empty":
                return bool(var_value)

        return False

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "branch": {"type": "string", "description": "匹配的分支名称"},
            "matched": {"type": "boolean", "description": "是否匹配到条件"}
        }

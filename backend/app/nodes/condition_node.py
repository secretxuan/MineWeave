from .base import BaseNode
from typing import Dict, Any, List
import re


class ConditionNode(BaseNode):
    """条件分支节点"""

    node_type = "condition"
    category = "flow"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        conditions: List[Dict[str, Any]] = config.get("conditions", [])

        # 支持单表达式模式（简单模式）
        expression = config.get("expression", "")
        if expression and not conditions:
            # 单表达式模式：解析表达式并求值
            result_branch = self._evaluate_simple_expression(expression, context)
            return {
                "branch": result_branch,
                "matched": result_branch == "true",
                "condition": expression,
                "success": True
            }

        # 多条件模式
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

    def _evaluate_simple_expression(self, expression: str, context: Dict[str, Any]) -> str:
        """评估简单表达式，返回 "true" 或 "false"

        支持的格式：
        - {{variable}} == value
        - {{variable}} != value
        - {{variable}} > value
        - {{variable}} < value
        - {{variable}} >= value
        - {{variable}} <= value
        - {{variable}} contains "substring"
        """
        try:
            # 解析表达式：提取变量、操作符、值
            pattern = r'\{\{([^}]+)\}\}\s*(==|!=|>=|<=|>|<|contains|not_contains)\s*(.+)'
            match = re.match(pattern, expression.strip())

            if not match:
                # 无法解析的表达式，尝试直接解析变量
                var_match = re.search(r'\{\{([^}]+)\}\}', expression)
                if var_match:
                    var_path = var_match.group(1).strip()
                    var_value = self._get_nested_value(context, var_path)
                    return "true" if var_value else "false"
                return "false"

            var_path = match.group(1).strip()
            operator = match.group(2)
            compare_value = match.group(3).strip()

            # 获取变量值
            var_value = self._get_nested_value(context, var_path)

            # 去除引号
            if (compare_value.startswith('"') and compare_value.endswith('"')) or \
               (compare_value.startswith("'") and compare_value.endswith("'")):
                compare_value = compare_value[1:-1]

            # 执行比较
            result = self._compare(var_value, operator, compare_value)
            return "true" if result else "false"

        except Exception:
            return "false"

    def _compare(self, var_value: Any, operator: str, compare_value: str) -> bool:
        """执行比较操作"""
        try:
            if operator == "==":
                return str(var_value) == str(compare_value)
            elif operator == "!=":
                return str(var_value) != str(compare_value)
            elif operator == ">":
                return float(var_value) > float(compare_value) if var_value else False
            elif operator == "<":
                return float(var_value) < float(compare_value) if var_value else False
            elif operator == ">=":
                return float(var_value) >= float(compare_value) if var_value else False
            elif operator == "<=":
                return float(var_value) <= float(compare_value) if var_value else False
            elif operator == "contains":
                return str(compare_value) in str(var_value) if var_value else False
            elif operator == "not_contains":
                return str(compare_value) not in str(var_value) if var_value else False
        except (ValueError, TypeError):
            return False
        return False

    def _evaluate_condition(self, condition: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """评估条件（多条件模式）"""
        expression = condition.get("expression", "")
        variable = condition.get("variable")
        operator = condition.get("operator", "==")
        value = condition.get("value")

        # 如果有表达式，尝试解析
        if expression and not variable:
            result = self._evaluate_simple_expression(expression, context)
            return result == "true"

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

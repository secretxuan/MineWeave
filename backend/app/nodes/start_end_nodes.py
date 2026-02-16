from .base import BaseNode
from typing import Dict, Any


class StartNode(BaseNode):
    """开始节点 - 工作流入口"""

    node_type = "start"
    category = "basic"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        inputs = config.get("inputs", [])

        result = {"success": True}

        # 设置输入变量
        for inp in inputs:
            name = inp.get("name")
            default_value = inp.get("default")
            value = context.get(name, default_value)
            result[name] = value

        return result


class EndNode(BaseNode):
    """结束节点 - 工作流出口"""

    node_type = "end"
    category = "basic"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        outputs = config.get("outputs", {})

        result = {"success": True}

        # 收集输出变量
        for key, value_path in outputs.items():
            value = self.resolve_value(value_path, context)
            result[key] = value

        return result

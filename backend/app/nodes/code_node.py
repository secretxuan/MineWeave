from .base import BaseNode
from typing import Dict, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor
import traceback


class CodeNode(BaseNode):
    """代码执行节点"""

    node_type = "code"
    category = "tool"

    def __init__(self, node_id: str, config: Dict[str, Any]):
        super().__init__(node_id, config)
        self.executor = ThreadPoolExecutor(max_workers=1)

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config
        language = config.get("language", "python")
        code = config.get("code", "")
        timeout = int(config.get("timeout", 30))

        if not code:
            return {"error": "代码为空", "success": False}

        if language != "python":
            return {"error": f"暂不支持的语言: {language}", "success": False}

        try:
            # 准备执行环境
            exec_globals = {
                "__builtins__": __builtins__,
                "context": context,
                "input": context.get("input", {}),
                "result": None
            }

            # 在线程池中执行代码
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                self.executor,
                lambda: self._execute_code(code, exec_globals, timeout)
            )

            result = exec_globals.get("result")

            return {
                "result": result,
                "output": str(result),
                "success": True
            }

        except Exception as e:
            return {
                "error": str(e),
                "traceback": traceback.format_exc(),
                "success": False
            }

    def _execute_code(self, code: str, exec_globals: dict, timeout: int):
        """执行Python代码"""
        exec(code, exec_globals)

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "result": {"type": "any", "description": "代码执行结果"},
            "output": {"type": "string", "description": "结果字符串表示"}
        }

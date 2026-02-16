from .base import BaseNode
from typing import Dict, Any
from ..services.llm_service import llm_service
import time


class LLMNode(BaseNode):
    """LLM节点 - 调用大语言模型"""

    node_type = "llm"
    category = "ai"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config

        # 获取模型配置
        model = config.get("model", "glm-4")
        temperature = float(config.get("temperature", 0.7))
        max_tokens = int(config.get("max_tokens", 2048))

        # 获取并渲染Prompt
        system_prompt = self.render_template(config.get("system_prompt", ""), context)
        user_prompt = self.render_template(config.get("user_prompt", ""), context)

        # 构建消息
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if user_prompt:
            messages.append({"role": "user", "content": user_prompt})

        # 调用LLM
        start_time = time.time()
        try:
            result = await llm_service.chat_completion(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            latency_ms = int((time.time() - start_time) * 1000)

            return {
                "content": result["content"],
                "usage": result.get("usage", {}),
                "model": model,
                "finish_reason": result.get("finish_reason", "stop"),
                "latency_ms": latency_ms,
                "success": True
            }
        except Exception as e:
            return {
                "content": "",
                "error": str(e),
                "success": False
            }

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "content": {"type": "string", "description": "AI响应内容"},
            "usage": {"type": "object", "description": "Token使用统计"},
            "model": {"type": "string", "description": "使用的模型"},
            "latency_ms": {"type": "number", "description": "响应时间(毫秒)"}
        }

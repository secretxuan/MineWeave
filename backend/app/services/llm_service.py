from typing import Dict, Any, Optional, AsyncGenerator
from zhipuai import ZhipuAI
from ..core.config import settings
from ..core.model_config import DEFAULT_LLM_MODEL, get_llm_model_config
import json
import re


class LLMService:
    def __init__(self):
        self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)
        self.default_model = DEFAULT_LLM_MODEL

    async def chat_completion(
        self,
        messages: list,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """调用智谱AI进行对话补全"""
        try:
            model = model or self.default_model

            # 获取模型配置，使用推荐的默认值
            model_config = get_llm_model_config(model)
            if temperature is None:
                temperature = model_config.get("default_temperature", 0.7)

            if stream:
                return await self._stream_chat(messages, model, temperature, max_tokens, **kwargs)
            else:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs
                )

                return {
                    "content": response.choices[0].message.content,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    },
                    "model": model,
                    "finish_reason": response.choices[0].finish_reason
                }
        except Exception as e:
            raise Exception(f"LLM调用失败: {str(e)}")

    async def _stream_chat(
        self,
        messages: list,
        model: str,
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """流式输出"""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                **kwargs
            )

            for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise Exception(f"LLM流式调用失败: {str(e)}")

    def render_prompt(self, template: str, variables: Dict[str, Any]) -> str:
        """渲染Prompt模板，支持嵌套变量路径 {{node.field}}"""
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
                return json.dumps(value, ensure_ascii=False)
            return str(value)

        result = re.sub(pattern, replace_match, result)
        return result

    def _get_nested_value(self, data: Dict[str, Any], path: str) -> Any:
        """获取嵌套值"""
        keys = path.split(".")
        value = data
        for key in keys:
            if value is None:
                return None
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return None
        return value

    def build_messages(
        self,
        system_prompt: str,
        user_prompt: str,
        variables: Dict[str, Any],
        history: Optional[list] = None
    ) -> list:
        """构建消息列表"""
        messages = []

        # 添加系统提示
        if system_prompt:
            messages.append({
                "role": "system",
                "content": self.render_prompt(system_prompt, variables)
            })

        # 添加历史消息
        if history:
            messages.extend(history)

        # 添加用户提示
        messages.append({
            "role": "user",
            "content": self.render_prompt(user_prompt, variables)
        })

        return messages


# 单例
llm_service = LLMService()

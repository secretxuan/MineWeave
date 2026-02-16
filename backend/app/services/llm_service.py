from typing import Dict, Any, Optional, AsyncGenerator
from zhipuai import ZhipuAI
from ..core.config import settings
import json


class LLMService:
    def __init__(self):
        self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)
        self.default_model = settings.ZHIPU_MODEL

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
        """渲染Prompt模板，替换变量"""
        result = template
        for key, value in variables.items():
            placeholder = "{{" + key + "}}"
            result = result.replace(placeholder, str(value))
        return result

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

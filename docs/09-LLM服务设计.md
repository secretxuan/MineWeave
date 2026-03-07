# MineWeave 技术架构文档（九）：LLM 服务设计

> 版本：1.0
> 更新日期：2026-03-03

---

## 目录

- [1. LLM 服务概述](#1-llm-服务概述)
- [2. 模型配置](#2-模型配置)
- [3. 智谱 API 调用](#3-智谱-api-调用)
- [4. 流式输出](#4-流式输出)
- [5. Prompt 模板渲染](#5-prompt-模板渲染)
- [6. Token 统计](#6-token-统计)
- [7. 错误处理与重试](#7-错误处理与重试)

---

## 1. LLM 服务概述

### 1.1 功能定位

LLM 服务是 MineWeave 的**AI 核心能力**提供者：

| 功能 | 描述 |
|------|------|
| **多模型支持** | 支持智谱 GLM 系列，可扩展其他模型 |
| **同步/流式输出** | 支持同步请求和 SSE 流式输出 |
| **Prompt 模板** | 支持变量插值的动态 Prompt 构建 |
| **Token 统计** | 记录 Token 消耗，支持成本分析 |
| **错误重试** | 自动重试机制，提高稳定性 |

### 1.2 支持的模型

| 模型 | 提供商 | 上下文长度 | 特点 |
|------|--------|------------|------|
| **GLM-4.6-Flash** | 智谱 | 128K | 推荐，速度快，性价比高 |
| **GLM-4.5** | 智谱 | 128K | 平衡版本 |
| **GLM-4** | 智谱 | 128K | 最强版本 |

### 1.3 服务架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                        LLMNode (节点层)                             │
│   - 获取配置 (model, prompt, temperature, etc.)                     │
│   - 变量插值 (render template)                                       │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     LLMService (服务层)                             │
│   - generate() 同步调用                                              │
│   - generate_stream() 流式调用                                       │
│   - render_prompt() 模板渲染                                         │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     zhipuai (SDK 层)                                 │
│   - ZhipuAI.chat.completions.create()                               │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     智谱 AI API (外部服务)                           │
│   - https://open.bigmodel.cn/api/paas/v4/chat/completions          │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. 模型配置

### 2.1 模型配置文件

```python
# backend/app/core/model_config.py

from typing import Dict, List, Optional
from pydantic import BaseModel
from enum import Enum

class ModelProvider(str, Enum):
    """模型提供商"""
    ZHIPU = "zhipu"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"

class ModelInfo(BaseModel):
    """模型信息"""
    id: str                      # 模型 ID
    name: str                    # 显示名称
    provider: ModelProvider      # 提供商
    max_tokens: int              # 最大上下文长度
    support_stream: bool = True  # 是否支持流式
    support_vision: bool = False # 是否支持图像
    pricing: Optional[Dict] = None  # 定价信息

# 可用模型列表
AVAILABLE_MODELS: Dict[str, ModelInfo] = {
    # 智谱 GLM 系列
    "glm-4.6-flash": ModelInfo(
        id="glm-4.6-flash",
        name="GLM-4.6-Flash",
        provider=ModelProvider.ZHIPU,
        max_tokens=128000,
        support_stream=True,
        pricing={
            "input": 0.0001,   # 每 1K tokens
            "output": 0.0001,
        }
    ),
    "glm-4.5": ModelInfo(
        id="glm-4.5",
        name="GLM-4.5",
        provider=ModelProvider.ZHIPU,
        max_tokens=128000,
        support_stream=True,
        pricing={
            "input": 0.0005,
            "output": 0.0005,
        }
    ),
    "glm-4": ModelInfo(
        id="glm-4",
        name="GLM-4",
        provider=ModelProvider.ZHIPU,
        max_tokens=128000,
        support_stream=True,
        pricing={
            "input": 0.001,
            "output": 0.001,
        }
    ),
}

# 默认模型
DEFAULT_MODEL = "glm-4.6-flash"

def get_model_info(model_id: str) -> Optional[ModelInfo]:
    """获取模型信息"""
    return AVAILABLE_MODELS.get(model_id)

def get_all_models() -> List[ModelInfo]:
    """获取所有可用模型"""
    return list(AVAILABLE_MODELS.values())

def get_models_by_provider(provider: ModelProvider) -> List[ModelInfo]:
    """按提供商获取模型"""
    return [m for m in AVAILABLE_MODELS.values() if m.provider == provider]
```

### 2.2 API Key 配置

```python
# backend/app/core/config.py

class Settings(BaseSettings):
    # ... 其他配置

    # 智谱 AI 配置
    ZHIPU_API_KEY: str = ""

    # 可扩展其他提供商
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
```

---

## 3. 智谱 API 调用

### 3.1 LLMService 基础实现

```python
# backend/app/services/llm_service.py

from typing import Dict, Any, List, AsyncGenerator, Optional
from zhipuai import ZhipuAI
from app.core.config import settings
from app.core.model_config import get_model_info, DEFAULT_MODEL

class LLMService:
    """LLM 服务"""

    def __init__(self):
        self.client = ZhipuAI(api_key=settings.ZHIPU_API_KEY)

    async def generate(
        self,
        model: str = DEFAULT_MODEL,
        messages: List[Dict] = None,
        system_prompt: str = None,
        user_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        同步生成响应

        Args:
            model: 模型 ID
            messages: 消息列表（与 system_prompt/user_prompt 二选一）
            system_prompt: 系统提示词
            user_prompt: 用户提示词
            temperature: 温度参数 (0-2)
            max_tokens: 最大输出 Token
            **kwargs: 其他参数

        Returns:
            {
                "content": "生成的内容",
                "tokens": {"prompt": 100, "completion": 200, "total": 300},
                "model": "glm-4.6-flash"
            }
        """
        # 验证模型
        model_info = get_model_info(model)
        if not model_info:
            raise ValueError(f"不支持的模型: {model}")

        # 构建 messages
        if messages is None:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            if user_prompt:
                messages.append({"role": "user", "content": user_prompt})

        if not messages:
            raise ValueError("必须提供 messages 或 user_prompt")

        try:
            # 调用 API
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )

            # 解析响应
            return {
                "content": response.choices[0].message.content,
                "tokens": {
                    "prompt": response.usage.prompt_tokens,
                    "completion": response.usage.completion_tokens,
                    "total": response.usage.total_tokens,
                },
                "model": model,
                "finish_reason": response.choices[0].finish_reason,
            }

        except Exception as e:
            raise LLMServiceError(f"LLM 调用失败: {str(e)}")

class LLMServiceError(Exception):
    """LLM 服务异常"""
    pass
```

### 3.2 多轮对话支持

```python
class LLMService:
    # ...

    async def chat(
        self,
        model: str = DEFAULT_MODEL,
        conversation_history: List[Dict] = None,
        user_message: str = None,
        system_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> Dict[str, Any]:
        """
        多轮对话

        Args:
            model: 模型 ID
            conversation_history: 对话历史 [{"role": "user/assistant", "content": "..."}]
            user_message: 当前用户消息
            system_prompt: 系统提示词
            temperature: 温度
            max_tokens: 最大 Token

        Returns:
            响应结果
        """
        messages = []

        # 添加系统提示词
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # 添加对话历史
        if conversation_history:
            messages.extend(conversation_history)

        # 添加当前消息
        if user_message:
            messages.append({"role": "user", "content": user_message})

        return await self.generate(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
```

---

## 4. 流式输出

### 4.1 SSE 流式响应

```python
from fastapi.responses import StreamingResponse
import json

class LLMService:
    # ...

    async def generate_stream(
        self,
        model: str = DEFAULT_MODEL,
        messages: List[Dict] = None,
        system_prompt: str = None,
        user_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> AsyncGenerator[str, None]:
        """
        流式生成响应

        Yields:
            SSE 格式的数据流
        """
        model_info = get_model_info(model)
        if not model_info:
            raise ValueError(f"不支持的模型: {model}")

        if not model_info.support_stream:
            raise ValueError(f"模型 {model} 不支持流式输出")

        # 构建 messages
        if messages is None:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            if user_prompt:
                messages.append({"role": "user", "content": user_prompt})

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )

            # 逐块返回
            for chunk in response:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'content': content})}\n\n"

            # 发送结束标记
            yield "data: [DONE]\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    def create_streaming_response(
        self,
        model: str = DEFAULT_MODEL,
        messages: List[Dict] = None,
        **kwargs
    ) -> StreamingResponse:
        """
        创建 FastAPI 流式响应

        Usage:
            @router.post("/chat/stream")
            async def chat_stream(request: ChatRequest):
                return llm_service.create_streaming_response(
                    model=request.model,
                    messages=request.messages
                )
        """
        return StreamingResponse(
            self.generate_stream(
                model=model,
                messages=messages,
                **kwargs
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
```

### 4.2 前端流式接收

```typescript
// frontend/src/utils/streamChat.ts

export async function streamChat(
  message: string,
  onChunk: (content: string) => void,
  onComplete: () => void,
  onError: (error: Error) => void
) {
  try {
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
      },
      body: JSON.stringify({ message }),
    })

    if (!response.ok) {
      throw new Error('请求失败')
    }

    const reader = response.body?.getReader()
    const decoder = new TextDecoder()

    if (!reader) {
      throw new Error('无法获取响应流')
    }

    while (true) {
      const { done, value } = await reader.read()

      if (done) {
        break
      }

      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)

          if (data === '[DONE]') {
            onComplete()
            return
          }

          try {
            const parsed = JSON.parse(data)
            if (parsed.content) {
              onChunk(parsed.content)
            }
            if (parsed.error) {
              onError(new Error(parsed.error))
              return
            }
          } catch {
            // 忽略解析错误
          }
        }
      }
    }
  } catch (error) {
    onError(error as Error)
  }
}

// 使用示例
streamChat(
  '你好',
  (content) => {
    // 逐字显示
    setMessages(prev => {
      const last = prev[prev.length - 1]
      if (last.role === 'assistant') {
        return [...prev.slice(0, -1), { ...last, content: last.content + content }]
      }
      return [...prev, { role: 'assistant', content }]
    })
  },
  () => {
    console.log('完成')
  },
  (error) => {
    console.error('错误:', error)
  }
)
```

---

## 5. Prompt 模板渲染

### 5.1 模板语法

MineWeave 使用 `{{variable}}` 语法进行变量插值：

```python
# 简单变量
"用户问题：{{input.query}}"

# 嵌套路径
"上下文：{{knowledge_1.documents.0.content}}"

# 系统变量
"当前时间：{{$system.time}}"
```

### 5.2 模板渲染实现

```python
import re
import json
from typing import Dict, Any

class PromptRenderer:
    """Prompt 模板渲染器"""

    # 变量匹配模式
    VARIABLE_PATTERN = r'\{\{([^}]+)\}\}'

    @classmethod
    def render(cls, template: str, context: Dict[str, Any]) -> str:
        """
        渲染 Prompt 模板

        Args:
            template: 包含 {{variable}} 的模板字符串
            context: 变量上下文

        Returns:
            渲染后的字符串
        """
        if not isinstance(template, str):
            return template

        def replace(match):
            path = match.group(1).strip()
            value = cls._get_value_by_path(context, path)

            # 如果值不存在，保留原始占位符
            if value is None:
                return match.group(0)

            # 处理不同类型的值
            if isinstance(value, (dict, list)):
                return json.dumps(value, ensure_ascii=False, indent=2)
            elif isinstance(value, bool):
                return str(value).lower()
            else:
                return str(value)

        return re.sub(cls.VARIABLE_PATTERN, replace, template)

    @staticmethod
    def _get_value_by_path(data: Dict[str, Any], path: str) -> Any:
        """
        通过路径获取嵌套值

        Args:
            data: 数据字典
            path: 点分隔路径，如 "knowledge_1.documents.0.content"

        Returns:
            路径对应的值
        """
        keys = path.split('.')
        value = data

        for key in keys:
            if value is None:
                return None

            if isinstance(value, dict):
                value = value.get(key)
            elif isinstance(value, list):
                # 处理数组索引
                if key.isdigit():
                    index = int(key)
                    if 0 <= index < len(value):
                        value = value[index]
                    else:
                        return None
                # 处理数组属性访问（如 documents.length）
                elif key == 'length':
                    return len(value)
                else:
                    return None
            else:
                return None

        return value

    @classmethod
    def extract_variables(cls, template: str) -> list:
        """
        提取模板中的所有变量

        Args:
            template: 模板字符串

        Returns:
            变量路径列表
        """
        matches = re.findall(cls.VARIABLE_PATTERN, template)
        return [m.strip() for m in matches]

    @classmethod
    def validate_template(cls, template: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        验证模板是否有未解析的变量

        Args:
            template: 模板字符串
            context: 变量上下文

        Returns:
            {
                "valid": True/False,
                "missing_variables": ["var1", "var2"],
                "resolved_template": "..."
            }
        """
        rendered = cls.render(template, context)

        # 检查是否还有未解析的变量
        remaining = re.findall(cls.VARIABLE_PATTERN, rendered)
        missing = [v.strip() for v in remaining]

        return {
            "valid": len(missing) == 0,
            "missing_variables": missing,
            "resolved_template": rendered,
        }
```

### 5.3 使用示例

```python
# 在 LLMNode 中使用
class LLMNode(BaseNode):
    async def execute(self, node_config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.get_config(node_config)

        # 渲染 Prompt
        system_prompt = PromptRenderer.render(
            config.get("system_prompt", ""),
            context
        )
        user_prompt = PromptRenderer.render(
            config.get("user_prompt", ""),
            context
        )

        # 调用 LLM
        response = await self.llm_service.generate(
            model=config.get("model", DEFAULT_MODEL),
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=config.get("temperature", 0.7),
            max_tokens=config.get("max_tokens", 2000),
        )

        return {
            "output": response["content"],
            "tokens": response["tokens"],
        }
```

### 5.4 高级模板功能

```python
class PromptRenderer:
    # ... 基础功能

    @classmethod
    def render_with_functions(cls, template: str, context: Dict[str, Any]) -> str:
        """
        支持函数调用的模板渲染

        支持的函数：
        - {{variable | upper}} - 转大写
        - {{variable | lower}} - 转小写
        - {{variable | truncate:100}} - 截断
        - {{variable | default:"默认值"}} - 默认值
        """
        # 扩展模式，支持管道函数
        pattern = r'\{\{([^}|]+)(?:\s*\|\s*([^}]+))?\}\}'

        def replace(match):
            path = match.group(1).strip()
            functions = match.group(2)

            value = cls._get_value_by_path(context, path)

            # 应用函数
            if functions:
                value = cls._apply_functions(value, functions)

            return str(value) if value is not None else ""

        return re.sub(pattern, replace, template)

    @staticmethod
    def _apply_functions(value: Any, functions: str) -> Any:
        """应用管道函数"""
        funcs = [f.strip() for f in functions.split('|')]

        for func in funcs:
            if func == 'upper':
                value = str(value).upper()
            elif func == 'lower':
                value = str(value).lower()
            elif func.startswith('truncate:'):
                length = int(func.split(':')[1])
                value = str(value)[:length] + '...' if len(str(value)) > length else value
            elif func.startswith('default:'):
                if value is None or value == '':
                    value = func.split(':', 1)[1].strip('"')

        return value
```

---

## 6. Token 统计

### 6.1 Token 使用记录

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class TokenUsage:
    """Token 使用记录"""
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    timestamp: datetime
    workflow_id: Optional[int] = None
    node_id: Optional[str] = None
    user_id: Optional[int] = None

class TokenTracker:
    """Token 追踪器"""

    def __init__(self, db: Session):
        self.db = db

    def record(self, usage: TokenUsage) -> None:
        """记录 Token 使用"""
        # 可以存入数据库或发送到监控系统
        pass

    def get_usage_stats(
        self,
        user_id: int,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> Dict[str, Any]:
        """获取用户 Token 使用统计"""
        pass
```

### 6.2 成本估算

```python
class CostCalculator:
    """成本计算器"""

    @staticmethod
    def calculate(
        model: str,
        prompt_tokens: int,
        completion_tokens: int
    ) -> float:
        """
        计算 API 调用成本

        Args:
            model: 模型 ID
            prompt_tokens: 输入 Token 数
            completion_tokens: 输出 Token 数

        Returns:
            成本（美元）
        """
        model_info = get_model_info(model)
        if not model_info or not model_info.pricing:
            return 0.0

        input_cost = (prompt_tokens / 1000) * model_info.pricing.get("input", 0)
        output_cost = (completion_tokens / 1000) * model_info.pricing.get("output", 0)

        return input_cost + output_cost
```

---

## 7. 错误处理与重试

### 7.1 错误类型

```python
from enum import Enum

class LLMErrorType(str, Enum):
    """LLM 错误类型"""
    RATE_LIMIT = "rate_limit"           # 限流
    TIMEOUT = "timeout"                 # 超时
    INVALID_REQUEST = "invalid_request" # 无效请求
    AUTH_ERROR = "auth_error"           # 认证错误
    MODEL_ERROR = "model_error"         # 模型错误
    NETWORK_ERROR = "network_error"     # 网络错误
    UNKNOWN = "unknown"                 # 未知错误

class LLMServiceError(Exception):
    """LLM 服务异常"""

    def __init__(self, message: str, error_type: LLMErrorType = LLMErrorType.UNKNOWN):
        self.message = message
        self.error_type = error_type
        super().__init__(message)
```

### 7.2 重试机制

```python
import asyncio
from functools import wraps
from typing import Callable, Type, Tuple

def with_retry(
    max_retries: int = 3,
    retry_delay: float = 1.0,
    exponential_backoff: bool = True,
    retryable_errors: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    重试装饰器

    Args:
        max_retries: 最大重试次数
        retry_delay: 初始延迟（秒）
        exponential_backoff: 是否使用指数退避
        retryable_errors: 可重试的异常类型
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except retryable_errors as e:
                    last_exception = e

                    if attempt < max_retries:
                        # 计算延迟
                        delay = retry_delay * (2 ** attempt) if exponential_backoff else retry_delay

                        print(f"LLM 调用失败，{delay}秒后重试 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
                        await asyncio.sleep(delay)
                    else:
                        print(f"LLM 调用失败，已达最大重试次数: {str(e)}")

            raise LLMServiceError(
                f"LLM 调用失败: {str(last_exception)}",
                error_type=LLMErrorType.UNKNOWN
            )

        return wrapper
    return decorator
```

### 7.3 带重试的服务

```python
class LLMService:
    # ...

    @with_retry(
        max_retries=3,
        retry_delay=1.0,
        exponential_backoff=True,
        retryable_errors=(ConnectionError, TimeoutError)
    )
    async def generate_with_retry(
        self,
        model: str = DEFAULT_MODEL,
        **kwargs
    ) -> Dict[str, Any]:
        """带重试的生成"""
        return await self.generate(model=model, **kwargs)

    async def generate(
        self,
        model: str = DEFAULT_MODEL,
        **kwargs
    ) -> Dict[str, Any]:
        """生成响应（带错误处理）"""
        try:
            # ... 调用 API

        except Exception as e:
            error_str = str(e).lower()

            # 识别错误类型
            if "rate limit" in error_str or "429" in error_str:
                raise LLMServiceError(
                    "API 请求频率超限，请稍后重试",
                    error_type=LLMErrorType.RATE_LIMIT
                )
            elif "timeout" in error_str:
                raise LLMServiceError(
                    "API 请求超时",
                    error_type=LLMErrorType.TIMEOUT
                )
            elif "401" in error_str or "403" in error_str or "api key" in error_str:
                raise LLMServiceError(
                    "API 认证失败，请检查 API Key",
                    error_type=LLMErrorType.AUTH_ERROR
                )
            elif "invalid" in error_str or "bad request" in error_str:
                raise LLMServiceError(
                    f"请求参数无效: {str(e)}",
                    error_type=LLMErrorType.INVALID_REQUEST
                )
            else:
                raise LLMServiceError(
                    f"LLM 调用失败: {str(e)}",
                    error_type=LLMErrorType.UNKNOWN
                )
```

### 7.4 降级策略

```python
class LLMService:
    # ...

    async def generate_with_fallback(
        self,
        preferred_model: str,
        fallback_models: List[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        带降级的生成

        如果首选模型失败，尝试备用模型
        """
        fallback_models = fallback_models or ["glm-4.5", "glm-4.6-flash"]
        models_to_try = [preferred_model] + [m for m in fallback_models if m != preferred_model]

        last_error = None

        for model in models_to_try:
            try:
                return await self.generate(model=model, **kwargs)
            except LLMServiceError as e:
                last_error = e
                print(f"模型 {model} 调用失败，尝试下一个模型")
                continue

        raise last_error or LLMServiceError("所有模型调用失败")
```

---

## 下一步

本文档介绍了 LLM 服务的设计与实现。接下来的文档将介绍部署与运维：

- **[10-部署与运维指南.md](./10-部署与运维指南.md)** - Docker 部署、环境配置、健康检查

"""
模型配置文件 - 可自定义配置 LLM 和 Embedding 模型
"""

# ============================================
# LLM 模型配置
# ============================================

# 智谱 GLM 系列模型
LLM_MODELS = {
    # GLM-4.6 系列（最新）
    "glm-4.6": {
        "name": "GLM-4.6",
        "description": "最新旗舰模型，355B参数，32B激活，编程和推理能力顶级",
        "max_tokens": 16384,
        "default_temperature": 0.7,
    },
    "glm-4.6-flash": {
        "name": "GLM-4.6-Flash",
        "description": "GLM-4.6 快速版本，性价比高",
        "max_tokens": 8192,
        "default_temperature": 0.7,
    },
    "glm-4.6v-flash": {
        "name": "GLM-4.6V-Flash (免费)",
        "description": "多模态模型，支持图像输入，免费使用",
        "max_tokens": 8192,
        "default_temperature": 0.7,
    },
    # GLM-4.5 系列
    "glm-4.5": {
        "name": "GLM-4.5",
        "description": "上一代旗舰模型",
        "max_tokens": 8192,
        "default_temperature": 0.6,
    },
    "glm-4.5-flash": {
        "name": "GLM-4.5-Flash",
        "description": "GLM-4.5 快速版本",
        "max_tokens": 4096,
        "default_temperature": 0.6,
    },
    # GLM-4 系列
    "glm-4": {
        "name": "GLM-4",
        "description": "经典模型，稳定可靠",
        "max_tokens": 4096,
        "default_temperature": 0.75,
    },
    "glm-4-flash": {
        "name": "GLM-4-Flash",
        "description": "GLM-4 快速版本，适合简单任务",
        "max_tokens": 4096,
        "default_temperature": 0.75,
    },
    "glm-4-plus": {
        "name": "GLM-4-Plus",
        "description": "GLM-4 增强版",
        "max_tokens": 8192,
        "default_temperature": 0.75,
    },
    # GLM-4 Air 系列
    "glm-4-air": {
        "name": "GLM-4-Air",
        "description": "轻量版，速度优先",
        "max_tokens": 4096,
        "default_temperature": 0.75,
    },
    "glm-4-airx": {
        "name": "GLM-4-AirX",
        "description": "超轻量版，极速响应",
        "max_tokens": 4096,
        "default_temperature": 0.75,
    },
}

# 默认 LLM 模型
DEFAULT_LLM_MODEL = "glm-4.6-flash"

# 前端显示的模型列表（按推荐顺序）
FRONTEND_LLM_OPTIONS = [
    {"value": "glm-4.6", "label": "GLM-4.6 (最新旗舰)"},
    {"value": "glm-4.6-flash", "label": "GLM-4.6-Flash (推荐)"},
    {"value": "glm-4.6v-flash", "label": "GLM-4.6V-Flash (免费/多模态)"},
    {"value": "glm-4.5", "label": "GLM-4.5"},
    {"value": "glm-4.5-flash", "label": "GLM-4.5-Flash"},
    {"value": "glm-4-plus", "label": "GLM-4-Plus"},
    {"value": "glm-4", "label": "GLM-4"},
    {"value": "glm-4-flash", "label": "GLM-4-Flash"},
    {"value": "glm-4-air", "label": "GLM-4-Air (极速)"},
]


# ============================================
# Embedding 模型配置
# ============================================

# Embedding 服务配置
EMBEDDING_CONFIG = {
    # 默认使用本地 Sentence Transformers
    "provider": "local",  # 可选: "local", "zhipu", "nvidia", "openai"

    # 本地模型配置
    "local": {
        "model_name": "all-MiniLM-L6-v2",
    },

    # 智谱 Embedding API
    "zhipu": {
        "model": "embedding-3",
        "api_key_env": "ZHIPU_API_KEY",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
    },

    # NVIDIA NIM Embedding
    "nvidia": {
        "model": "nvidia/nv-embedqa-e5-v5",
        "api_key_env": "NVIDIA_API_KEY",
        "base_url": "https://integrate.api.nvidia.com/v1",
    },

    # OpenAI Embedding
    "openai": {
        "model": "text-embedding-3-small",
        "api_key_env": "OPENAI_API_KEY",
        "base_url": "https://api.openai.com/v1",
    },
}

# 默认 Embedding 提供商
DEFAULT_EMBEDDING_PROVIDER = "local"


# ============================================
# API 配置
# ============================================

# 智谱 API 配置
ZHIPU_API_CONFIG = {
    "base_url": "https://open.bigmodel.cn/api/paas/v4",
    "api_key_env": "ZHIPU_API_KEY",
    "timeout": 60,
}

# 获取 API Key 的辅助函数
def get_api_key(env_name: str) -> str:
    """从环境变量获取 API Key"""
    import os
    return os.getenv(env_name, "")


def get_llm_model_config(model_name: str) -> dict:
    """获取 LLM 模型配置"""
    return LLM_MODELS.get(model_name, LLM_MODELS[DEFAULT_LLM_MODEL])


def get_embedding_config() -> dict:
    """获取 Embedding 配置"""
    provider = EMBEDDING_CONFIG.get("provider", DEFAULT_EMBEDDING_PROVIDER)
    return EMBEDDING_CONFIG.get(provider, EMBEDDING_CONFIG[DEFAULT_EMBEDDING_PROVIDER])

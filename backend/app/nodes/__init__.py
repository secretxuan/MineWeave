from .base import BaseNode
from .llm_node import LLMNode
from .knowledge_node import KnowledgeNode
from .condition_node import ConditionNode
from .variable_node import VariableNode
from .loop_node import LoopNode
from .http_node import HttpNode
from .code_node import CodeNode
from .start_end_nodes import StartNode, EndNode

# 节点类型映射
NODE_TYPES = {
    "start": StartNode,
    "end": EndNode,
    "llm": LLMNode,
    "knowledge": KnowledgeNode,
    "condition": ConditionNode,
    "variable": VariableNode,
    "loop": LoopNode,
    "http": HttpNode,
    "code": CodeNode,
}

# 节点分类
NODE_CATEGORIES = {
    "basic": {
        "name": "基础",
        "nodes": ["start", "end", "variable"]
    },
    "ai": {
        "name": "AI",
        "nodes": ["llm", "knowledge"]
    },
    "flow": {
        "name": "流程控制",
        "nodes": ["condition", "loop"]
    },
    "tool": {
        "name": "工具",
        "nodes": ["http", "code"]
    }
}

# 节点定义（用于前端展示）
NODE_DEFINITIONS = {
    "start": {
        "type": "start",
        "label": "开始",
        "icon": "play",
        "category": "basic",
        "description": "工作流入口，定义输入变量",
        "inputs": [],
        "outputs": [{"name": "output", "type": "object"}],
        "config_schema": {
            "inputs": {
                "type": "array",
                "label": "输入变量",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "label": "变量名"},
                        "type": {"type": "string", "label": "类型", "enum": ["string", "number", "boolean", "object"]},
                        "default": {"type": "any", "label": "默认值"},
                        "required": {"type": "boolean", "label": "必填"}
                    }
                }
            }
        }
    },
    "end": {
        "type": "end",
        "label": "结束",
        "icon": "stop",
        "category": "basic",
        "description": "工作流出口，定义输出变量",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [],
        "config_schema": {
            "outputs": {
                "type": "object",
                "label": "输出变量映射"
            }
        }
    },
    "llm": {
        "type": "llm",
        "label": "LLM",
        "icon": "robot",
        "category": "ai",
        "description": "调用大语言模型",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [
            {"name": "content", "type": "string"},
            {"name": "usage", "type": "object"}
        ],
        "config_schema": {
            "model": {"type": "string", "label": "模型", "default": "glm-4"},
            "system_prompt": {"type": "string", "label": "系统提示词", "widget": "textarea"},
            "user_prompt": {"type": "string", "label": "用户提示词", "widget": "textarea"},
            "temperature": {"type": "number", "label": "温度", "default": 0.7, "min": 0, "max": 2},
            "max_tokens": {"type": "number", "label": "最大Token", "default": 2048}
        }
    },
    "knowledge": {
        "type": "knowledge",
        "label": "知识库检索",
        "icon": "database",
        "category": "ai",
        "description": "RAG向量检索",
        "inputs": [{"name": "query", "type": "string"}],
        "outputs": [
            {"name": "results", "type": "array"},
            {"name": "context", "type": "string"}
        ],
        "config_schema": {
            "knowledge_base_id": {"type": "string", "label": "知识库ID"},
            "query": {"type": "string", "label": "查询内容", "widget": "textarea"},
            "top_k": {"type": "number", "label": "返回数量", "default": 5},
            "score_threshold": {"type": "number", "label": "相似度阈值", "default": 0.0}
        }
    },
    "condition": {
        "type": "condition",
        "label": "条件分支",
        "icon": "git-branch",
        "category": "flow",
        "description": "If-Else条件判断",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [
            {"name": "true", "type": "object"},
            {"name": "false", "type": "object"}
        ],
        "config_schema": {
            "conditions": {
                "type": "array",
                "label": "条件列表",
                "items": {
                    "type": "object",
                    "properties": {
                        "variable": {"type": "string", "label": "变量"},
                        "operator": {"type": "string", "label": "操作符", "enum": ["==", "!=", ">", "<", ">=", "<=", "contains", "not_contains", "is_empty", "is_not_empty"]},
                        "value": {"type": "any", "label": "值"},
                        "branch": {"type": "string", "label": "分支名"}
                    }
                }
            }
        }
    },
    "variable": {
        "type": "variable",
        "label": "变量设置",
        "icon": "edit",
        "category": "basic",
        "description": "设置/修改变量",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [{"name": "output", "type": "object"}],
        "config_schema": {
            "variables": {
                "type": "array",
                "label": "变量列表",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "label": "变量名"},
                        "value": {"type": "any", "label": "值"},
                        "type": {"type": "string", "label": "类型", "enum": ["string", "number", "boolean", "json"]}
                    }
                }
            }
        }
    },
    "loop": {
        "type": "loop",
        "label": "循环",
        "icon": "repeat",
        "category": "flow",
        "description": "迭代处理数组",
        "inputs": [{"name": "items", "type": "array"}],
        "outputs": [{"name": "item", "type": "any"}],
        "config_schema": {
            "items": {"type": "string", "label": "数组变量"},
            "item_variable": {"type": "string", "label": "元素变量名", "default": "item"},
            "index_variable": {"type": "string", "label": "索引变量名", "default": "index"}
        }
    },
    "http": {
        "type": "http",
        "label": "HTTP请求",
        "icon": "globe",
        "category": "tool",
        "description": "调用外部API",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [
            {"name": "data", "type": "object"},
            {"name": "status_code", "type": "number"}
        ],
        "config_schema": {
            "method": {"type": "string", "label": "方法", "enum": ["GET", "POST", "PUT", "DELETE", "PATCH"], "default": "GET"},
            "url": {"type": "string", "label": "URL"},
            "headers": {"type": "object", "label": "请求头"},
            "body": {"type": "object", "label": "请求体"},
            "timeout": {"type": "number", "label": "超时(秒)", "default": 30}
        }
    },
    "code": {
        "type": "code",
        "label": "代码执行",
        "icon": "code",
        "category": "tool",
        "description": "Python/JavaScript脚本",
        "inputs": [{"name": "input", "type": "object"}],
        "outputs": [{"name": "result", "type": "any"}],
        "config_schema": {
            "language": {"type": "string", "label": "语言", "enum": ["python"], "default": "python"},
            "code": {"type": "string", "label": "代码", "widget": "code"},
            "timeout": {"type": "number", "label": "超时(秒)", "default": 30}
        }
    }
}


def get_node_instance(node_type: str, node_id: str, config: dict, db=None) -> BaseNode:
    """获取节点实例"""
    node_class = NODE_TYPES.get(node_type)
    if not node_class:
        raise ValueError(f"未知的节点类型: {node_type}")

    if node_type == "knowledge":
        return node_class(node_id, config, db)
    return node_class(node_id, config)

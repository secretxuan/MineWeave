"""
节点系统测试
覆盖: 节点定义 API、BaseNode 模板渲染、各节点类型单元测试
"""
import pytest
import asyncio
from app.nodes import NODE_TYPES, NODE_CATEGORIES, NODE_DEFINITIONS, get_node_instance
from app.nodes.base import BaseNode
from app.nodes.start_end_nodes import StartNode, EndNode
from app.nodes.variable_node import VariableNode
from app.nodes.condition_node import ConditionNode
from app.nodes.code_node import CodeNode


class TestNodeDefinitionsAPI:
    """节点定义 API 测试"""

    def test_get_categories(self, client):
        """获取节点分类"""
        resp = client.get("/api/nodes/categories")
        assert resp.status_code == 200
        data = resp.json()
        assert "basic" in data
        assert "ai" in data
        assert "flow" in data
        assert "tool" in data

    def test_get_all_definitions(self, client):
        """获取所有节点定义"""
        resp = client.get("/api/nodes/definitions")
        assert resp.status_code == 200
        data = resp.json()
        assert "start" in data
        assert "end" in data
        assert "llm" in data
        assert "condition" in data
        assert "variable" in data
        assert "loop" in data
        assert "http" in data
        assert "code" in data

    def test_get_single_definition(self, client):
        """获取单个节点定义"""
        resp = client.get("/api/nodes/definitions/llm")
        assert resp.status_code == 200
        data = resp.json()
        assert data["type"] == "llm"
        assert data["label"] == "LLM"

    def test_get_nonexistent_definition(self, client):
        """获取不存在的节点定义"""
        resp = client.get("/api/nodes/definitions/nonexistent")
        assert resp.status_code == 404


class TestBaseNodeTemplateRendering:
    """BaseNode 模板渲染和变量解析测试"""

    def test_render_simple_variable(self):
        """简单变量替换"""
        node = StartNode("test", {})
        result = node.render_template("Hello {{name}}", {"name": "World"})
        assert result == "Hello World"

    def test_render_nested_variable(self):
        """嵌套路径变量替换"""
        node = StartNode("test", {})
        result = node.render_template(
            "User: {{user.name}}",
            {"user": {"name": "Alice"}}
        )
        assert result == "User: Alice"

    def test_render_missing_variable(self):
        """缺失变量保留占位符"""
        node = StartNode("test", {})
        result = node.render_template("Hello {{missing}}", {})
        assert result == "Hello {{missing}}"

    def test_render_dict_variable(self):
        """字典类型变量序列化为 JSON"""
        node = StartNode("test", {})
        result = node.render_template("Data: {{data}}", {
            "data": {"key": "value"}
        })
        assert "key" in result
        assert "value" in result

    def test_resolve_value_string_template(self):
        """resolve_value 处理模板字符串"""
        node = StartNode("test", {})
        result = node.resolve_value("{{input.message}}", {
            "input": {"message": "hello"}
        })
        assert result == "hello"

    def test_resolve_value_non_string(self):
        """resolve_value 处理非字符串值"""
        node = StartNode("test", {})
        assert node.resolve_value(42, {}) == 42
        assert node.resolve_value(True, {}) is True

    def test_get_nested_value_array_index(self):
        """数组索引访问"""
        node = StartNode("test", {})
        result = node._get_nested_value(
            {"items": ["a", "b", "c"]},
            "items[1]"
        )
        assert result == "b"

    def test_get_nested_value_deep_path(self):
        """深层路径访问"""
        node = StartNode("test", {})
        result = node._get_nested_value(
            {"a": {"b": {"c": "deep"}}},
            "a.b.c"
        )
        assert result == "deep"


class TestStartNode:
    """开始节点测试"""

    def test_execute(self):
        """Start 节点执行"""
        node = StartNode("start_1", {})
        context = {"input": {"message": "hello"}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert result is not None

    def test_execute_with_inputs_config(self):
        """Start 节点带 inputs 配置"""
        node = StartNode("start_1", {
            "inputs": [
                {"name": "query", "type": "string", "default": "default_query"}
            ]
        })
        context = {"input": {}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert result is not None


class TestEndNode:
    """结束节点测试"""

    def test_execute(self):
        """End 节点执行"""
        node = EndNode("end_1", {"outputs": {"result": "{{var_1.greeting}}"}})
        context = {"var_1": {"greeting": "Hello!"}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert result is not None


class TestVariableNode:
    """变量设置节点测试"""

    def test_set_variables(self):
        """设置变量"""
        node = VariableNode("var_1", {
            "variables": [
                {"name": "greeting", "value": "Hello World", "type": "string"},
                {"name": "count", "value": "42", "type": "number"}
            ]
        })
        context = {"input": {}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert result.get("greeting") == "Hello World"


class TestConditionNode:
    """条件分支节点测试"""

    def test_condition_true(self):
        """条件为真"""
        node = ConditionNode("cond_1", {
            "conditions": [
                {"variable": "input.flag", "operator": "==", "value": True}
            ]
        })
        context = {"input": {"flag": True}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert "branch" in result

    def test_condition_false(self):
        """条件为假"""
        node = ConditionNode("cond_1", {
            "conditions": [
                {"variable": "input.flag", "operator": "==", "value": True}
            ]
        })
        context = {"input": {"flag": False}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert "branch" in result


class TestCodeNode:
    """代码执行节点测试"""

    def test_execute_python(self):
        """执行 Python 代码"""
        node = CodeNode("code_1", {
            "language": "python",
            "code": "result = 1 + 2",
            "timeout": 5
        })
        context = {"input": {}}
        result = asyncio.get_event_loop().run_until_complete(node.execute(context))
        assert result is not None


class TestGetNodeInstance:
    """节点工厂函数测试"""

    def test_get_start_node(self):
        """获取 start 节点实例"""
        node = get_node_instance("start", "test_id", {})
        assert isinstance(node, StartNode)

    def test_get_end_node(self):
        """获取 end 节点实例"""
        node = get_node_instance("end", "test_id", {})
        assert isinstance(node, EndNode)

    def test_get_unknown_node_raises(self):
        """获取未知节点类型应抛出异常"""
        with pytest.raises(ValueError, match="未知的节点类型"):
            get_node_instance("unknown_type", "test_id", {})

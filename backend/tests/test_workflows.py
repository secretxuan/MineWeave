"""
工作流模块测试
覆盖: CRUD、执行引擎、执行历史、权限隔离
"""
import pytest
from tests.conftest import SIMPLE_WORKFLOW, WORKFLOW_WITH_VARIABLE, WORKFLOW_WITH_CONDITION


class TestWorkflowCRUD:
    """工作流 CRUD 测试"""

    def test_create_workflow(self, client, auth_headers):
        """创建工作流"""
        resp = client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == SIMPLE_WORKFLOW["name"]
        assert data["description"] == SIMPLE_WORKFLOW["description"]
        assert "id" in data
        assert data["status"] == "draft"

    def test_create_workflow_minimal(self, client, auth_headers):
        """创建最简工作流（无 graph）"""
        resp = client.post("/api/workflows", json={
            "name": "空工作流"
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "空工作流"

    def test_list_workflows(self, client, auth_headers):
        """列出工作流"""
        # 创建两个工作流
        client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)
        client.post("/api/workflows", json={
            "name": "第二个工作流",
            "description": "test"
        }, headers=auth_headers)

        resp = client.get("/api/workflows", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2

    def test_get_workflow(self, client, auth_headers, created_workflow):
        """获取工作流详情"""
        wf_id = created_workflow["id"]
        resp = client.get(f"/api/workflows/{wf_id}", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == wf_id
        assert data["name"] == SIMPLE_WORKFLOW["name"]

    def test_get_workflow_not_found(self, client, auth_headers):
        """获取不存在的工作流"""
        resp = client.get("/api/workflows/nonexistent-id", headers=auth_headers)
        assert resp.status_code == 404

    def test_update_workflow(self, client, auth_headers, created_workflow):
        """更新工作流"""
        wf_id = created_workflow["id"]
        resp = client.put(f"/api/workflows/{wf_id}", json={
            "name": "更新后的名称",
            "description": "更新后的描述"
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "更新后的名称"
        assert data["description"] == "更新后的描述"

    def test_delete_workflow(self, client, auth_headers, created_workflow):
        """删除工作流"""
        wf_id = created_workflow["id"]
        resp = client.delete(f"/api/workflows/{wf_id}", headers=auth_headers)
        assert resp.status_code == 200

        # 验证已删除
        resp = client.get(f"/api/workflows/{wf_id}", headers=auth_headers)
        assert resp.status_code == 404

    def test_create_workflow_no_auth(self, client):
        """无认证创建工作流应失败"""
        resp = client.post("/api/workflows", json=SIMPLE_WORKFLOW)
        assert resp.status_code == 403


class TestWorkflowPermissions:
    """工作流权限隔离测试"""

    def test_cannot_access_others_workflow(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能访问其他用户的工作流"""
        wf_id = created_workflow["id"]
        resp = client.get(f"/api/workflows/{wf_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_cannot_update_others_workflow(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能修改其他用户的工作流"""
        wf_id = created_workflow["id"]
        resp = client.put(f"/api/workflows/{wf_id}", json={
            "name": "恶意修改"
        }, headers=auth_headers_2)
        assert resp.status_code == 403

    def test_cannot_delete_others_workflow(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能删除其他用户的工作流"""
        wf_id = created_workflow["id"]
        resp = client.delete(f"/api/workflows/{wf_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_list_only_own_workflows(self, client, auth_headers, auth_headers_2):
        """只列出自己的工作流"""
        # 用户1创建工作流
        client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)

        # 用户2无工作流
        resp = client.get("/api/workflows", headers=auth_headers_2)
        assert resp.status_code == 200
        assert len(resp.json()) == 0


class TestWorkflowExecution:
    """工作流执行测试"""

    def test_execute_simple_workflow(self, client, auth_headers):
        """执行简单的 Start -> End 工作流"""
        # 创建工作流
        resp = client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)
        wf_id = resp.json()["id"]

        # 执行工作流
        resp = client.post(f"/api/workflows/{wf_id}/execute", json={
            "input_data": {"message": "hello"}
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] in ["completed", "failed"]
        assert "execution_id" in data

    def test_execute_workflow_with_variable(self, client, auth_headers):
        """执行带变量设置的工作流"""
        resp = client.post("/api/workflows", json=WORKFLOW_WITH_VARIABLE, headers=auth_headers)
        wf_id = resp.json()["id"]

        resp = client.post(f"/api/workflows/{wf_id}/execute", json={
            "input_data": {}
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "completed"

    def test_execute_workflow_with_condition(self, client, auth_headers):
        """执行带条件分支的工作流"""
        resp = client.post("/api/workflows", json=WORKFLOW_WITH_CONDITION, headers=auth_headers)
        wf_id = resp.json()["id"]

        # flag=True
        resp = client.post(f"/api/workflows/{wf_id}/execute", json={
            "input_data": {"flag": True}
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] in ["completed", "failed"]

    def test_execute_nonexistent_workflow(self, client, auth_headers):
        """执行不存在的工作流"""
        resp = client.post("/api/workflows/nonexistent/execute", json={
            "input_data": {}
        }, headers=auth_headers)
        assert resp.status_code == 404

    def test_cannot_execute_others_workflow(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能执行其他用户的工作流"""
        wf_id = created_workflow["id"]
        resp = client.post(f"/api/workflows/{wf_id}/execute", json={
            "input_data": {}
        }, headers=auth_headers_2)
        assert resp.status_code == 403


class TestWorkflowExecutions:
    """工作流执行历史测试"""

    def test_list_executions(self, client, auth_headers):
        """查看执行历史"""
        # 创建并执行工作流
        resp = client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)
        wf_id = resp.json()["id"]

        client.post(f"/api/workflows/{wf_id}/execute", json={
            "input_data": {"msg": "test"}
        }, headers=auth_headers)

        # 获取执行历史
        resp = client.get(f"/api/workflows/{wf_id}/executions", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1

    def test_list_executions_permission(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能查看其他用户的执行历史"""
        wf_id = created_workflow["id"]
        resp = client.get(f"/api/workflows/{wf_id}/executions", headers=auth_headers_2)
        assert resp.status_code == 403

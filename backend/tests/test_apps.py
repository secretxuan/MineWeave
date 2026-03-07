"""
应用管理模块测试
覆盖: CRUD、API Key、权限隔离
"""
import pytest
from tests.conftest import SIMPLE_WORKFLOW


class TestAppCRUD:
    """应用 CRUD 测试"""

    def test_create_app(self, client, auth_headers, created_workflow):
        """创建应用"""
        resp = client.post("/api/apps", json={
            "name": "测试应用",
            "description": "测试用",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "测试应用"
        assert data["api_key"].startswith("sk-")
        assert data["is_active"] is True

    def test_create_app_nonexistent_workflow(self, client, auth_headers):
        """创建应用时工作流不存在"""
        resp = client.post("/api/apps", json={
            "name": "无效应用",
            "workflow_id": "nonexistent-id",
            "app_type": "chat"
        }, headers=auth_headers)
        assert resp.status_code == 404

    def test_list_apps(self, client, auth_headers, created_workflow):
        """列出应用"""
        client.post("/api/apps", json={
            "name": "App1",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)

        resp = client.get("/api/apps", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) == 1

    def test_get_app(self, client, auth_headers, created_workflow):
        """获取应用详情"""
        create_resp = client.post("/api/apps", json={
            "name": "详细App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        app_id = create_resp.json()["id"]

        resp = client.get(f"/api/apps/{app_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "详细App"

    def test_get_app_not_found(self, client, auth_headers):
        """获取不存在的应用"""
        resp = client.get("/api/apps/nonexistent-id", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_app(self, client, auth_headers, created_workflow):
        """删除应用"""
        create_resp = client.post("/api/apps", json={
            "name": "待删除App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        app_id = create_resp.json()["id"]

        resp = client.delete(f"/api/apps/{app_id}", headers=auth_headers)
        assert resp.status_code == 200

        # 验证已删除
        resp = client.get(f"/api/apps/{app_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestAppAPIKey:
    """API Key 测试"""

    def test_regenerate_api_key(self, client, auth_headers, created_workflow):
        """重新生成 API Key"""
        create_resp = client.post("/api/apps", json={
            "name": "RegenApp",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        app_id = create_resp.json()["id"]
        old_key = create_resp.json()["api_key"]

        resp = client.post(f"/api/apps/{app_id}/regenerate-key", headers=auth_headers)
        assert resp.status_code == 200
        new_key = resp.json()["api_key"]
        assert new_key.startswith("sk-")
        assert new_key != old_key


class TestAppPermissions:
    """应用权限隔离测试"""

    def test_cannot_access_others_app(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能访问其他用户的应用"""
        create_resp = client.post("/api/apps", json={
            "name": "User1App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        app_id = create_resp.json()["id"]

        resp = client.get(f"/api/apps/{app_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_cannot_delete_others_app(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能删除其他用户的应用"""
        create_resp = client.post("/api/apps", json={
            "name": "User1App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)
        app_id = create_resp.json()["id"]

        resp = client.delete(f"/api/apps/{app_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_cannot_use_others_workflow(self, client, auth_headers, auth_headers_2, created_workflow):
        """不能使用其他用户的工作流创建应用"""
        resp = client.post("/api/apps", json={
            "name": "跨用户App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers_2)
        assert resp.status_code == 403

    def test_list_only_own_apps(self, client, auth_headers, auth_headers_2, created_workflow):
        """只列出自己的应用"""
        client.post("/api/apps", json={
            "name": "User1App",
            "workflow_id": created_workflow["id"],
            "app_type": "chat"
        }, headers=auth_headers)

        resp = client.get("/api/apps", headers=auth_headers_2)
        assert resp.status_code == 200
        assert len(resp.json()) == 0

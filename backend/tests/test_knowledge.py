"""
知识库模块测试
覆盖: CRUD、权限隔离
"""
import pytest


class TestKnowledgeBaseCRUD:
    """知识库 CRUD 测试"""

    def test_create_knowledge_base(self, client, auth_headers):
        """创建知识库"""
        resp = client.post("/api/knowledge", json={
            "name": "测试知识库",
            "description": "用于测试的知识库",
            "chunk_size": 500,
            "chunk_overlap": 50
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "测试知识库"
        assert "id" in data
        assert data["documents_count"] == 0

    def test_list_knowledge_bases(self, client, auth_headers):
        """列出知识库"""
        # 创建两个知识库
        client.post("/api/knowledge", json={"name": "KB1"}, headers=auth_headers)
        client.post("/api/knowledge", json={"name": "KB2"}, headers=auth_headers)

        resp = client.get("/api/knowledge", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_get_knowledge_base(self, client, auth_headers):
        """获取知识库详情"""
        create_resp = client.post("/api/knowledge", json={
            "name": "详细KB"
        }, headers=auth_headers)
        kb_id = create_resp.json()["id"]

        resp = client.get(f"/api/knowledge/{kb_id}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "详细KB"

    def test_get_knowledge_base_not_found(self, client, auth_headers):
        """获取不存在的知识库"""
        resp = client.get("/api/knowledge/nonexistent-id", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_knowledge_base(self, client, auth_headers):
        """删除知识库"""
        create_resp = client.post("/api/knowledge", json={
            "name": "待删除KB"
        }, headers=auth_headers)
        kb_id = create_resp.json()["id"]

        resp = client.delete(f"/api/knowledge/{kb_id}", headers=auth_headers)
        assert resp.status_code == 200

        # 验证已删除
        resp = client.get(f"/api/knowledge/{kb_id}", headers=auth_headers)
        assert resp.status_code == 404


class TestKnowledgeBasePermissions:
    """知识库权限隔离测试"""

    def test_cannot_access_others_kb(self, client, auth_headers, auth_headers_2):
        """不能访问其他用户的知识库"""
        create_resp = client.post("/api/knowledge", json={
            "name": "用户1的KB"
        }, headers=auth_headers)
        kb_id = create_resp.json()["id"]

        resp = client.get(f"/api/knowledge/{kb_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_cannot_delete_others_kb(self, client, auth_headers, auth_headers_2):
        """不能删除其他用户的知识库"""
        create_resp = client.post("/api/knowledge", json={
            "name": "用户1的KB"
        }, headers=auth_headers)
        kb_id = create_resp.json()["id"]

        resp = client.delete(f"/api/knowledge/{kb_id}", headers=auth_headers_2)
        assert resp.status_code == 403

    def test_list_only_own_kbs(self, client, auth_headers, auth_headers_2):
        """只列出自己的知识库"""
        client.post("/api/knowledge", json={"name": "用户1KB"}, headers=auth_headers)

        resp = client.get("/api/knowledge", headers=auth_headers_2)
        assert resp.status_code == 200
        assert len(resp.json()) == 0


class TestKnowledgeDocuments:
    """知识库文档测试"""

    def test_list_documents_empty(self, client, auth_headers):
        """空知识库的文档列表"""
        create_resp = client.post("/api/knowledge", json={
            "name": "空KB"
        }, headers=auth_headers)
        kb_id = create_resp.json()["id"]

        resp = client.get(f"/api/knowledge/{kb_id}/documents", headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) == 0

"""
用户认证模块测试
覆盖: 注册、登录、获取当前用户
"""
import pytest
from tests.conftest import TEST_USER, TEST_USER_2


class TestUserRegistration:
    """用户注册测试"""

    def test_register_success(self, client):
        """正常注册"""
        resp = client.post("/api/users/register", json=TEST_USER)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == TEST_USER["email"]
        assert data["username"] == TEST_USER["username"]
        assert "id" in data
        assert "hashed_password" not in data  # 不应返回密码

    def test_register_duplicate_email(self, client, registered_user):
        """重复邮箱注册应失败"""
        resp = client.post("/api/users/register", json=TEST_USER)
        assert resp.status_code == 400
        assert "已被注册" in resp.json()["detail"]

    def test_register_invalid_email(self, client):
        """无效邮箱格式"""
        resp = client.post("/api/users/register", json={
            "email": "not-an-email",
            "username": "test",
            "password": "Test123456"
        })
        assert resp.status_code == 422  # Pydantic 校验失败

    def test_register_missing_fields(self, client):
        """缺少必填字段"""
        resp = client.post("/api/users/register", json={"email": "a@b.com"})
        assert resp.status_code == 422


class TestUserLogin:
    """用户登录测试"""

    def test_login_success(self, client, registered_user):
        """正常登录"""
        resp = client.post("/api/users/login", json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client, registered_user):
        """密码错误"""
        resp = client.post("/api/users/login", json={
            "email": TEST_USER["email"],
            "password": "WrongPassword123"
        })
        assert resp.status_code == 401

    def test_login_nonexistent_user(self, client):
        """不存在的用户"""
        resp = client.post("/api/users/login", json={
            "email": "nonexistent@example.com",
            "password": "Test123456"
        })
        assert resp.status_code == 401


class TestGetCurrentUser:
    """获取当前用户信息测试"""

    def test_get_me_success(self, client, auth_headers):
        """有效 token 获取用户信息"""
        resp = client.get("/api/users/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == TEST_USER["email"]
        assert data["username"] == TEST_USER["username"]

    def test_get_me_no_token(self, client):
        """无 token 应返回 403"""
        resp = client.get("/api/users/me")
        assert resp.status_code == 403

    def test_get_me_invalid_token(self, client):
        """无效 token"""
        resp = client.get("/api/users/me", headers={
            "Authorization": "Bearer invalid-token-xxx"
        })
        assert resp.status_code == 401

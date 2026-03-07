"""
MineWeave 测试基础设施
- 内存 SQLite 测试数据库
- FastAPI TestClient
- 测试 fixtures（用户、token、工作流等）
"""
import pytest
import os
import sys

# 确保可以导入 backend 包
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app


# 使用内存 SQLite 作为测试数据库
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 覆盖数据库依赖
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """每个测试函数前创建表，测试后清理"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """FastAPI 测试客户端"""
    return TestClient(app)


@pytest.fixture
def db_session():
    """数据库会话"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- 测试数据 ----------

TEST_USER = {
    "email": "test@example.com",
    "username": "testuser",
    "password": "Test123456"
}

TEST_USER_2 = {
    "email": "user2@example.com",
    "username": "user2",
    "password": "Test123456"
}


@pytest.fixture
def registered_user(client):
    """注册一个测试用户并返回用户信息"""
    resp = client.post("/api/users/register", json=TEST_USER)
    assert resp.status_code == 200, f"注册失败: {resp.text}"
    return resp.json()


@pytest.fixture
def auth_token(client, registered_user):
    """登录并返回 JWT token"""
    resp = client.post("/api/users/login", json={
        "email": TEST_USER["email"],
        "password": TEST_USER["password"]
    })
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    return resp.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """带认证的请求头"""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def registered_user_2(client):
    """注册第二个测试用户"""
    resp = client.post("/api/users/register", json=TEST_USER_2)
    assert resp.status_code == 200
    return resp.json()


@pytest.fixture
def auth_headers_2(client, registered_user_2):
    """第二个用户的认证头"""
    resp = client.post("/api/users/login", json={
        "email": TEST_USER_2["email"],
        "password": TEST_USER_2["password"]
    })
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


# ---------- 工作流测试数据 ----------

SIMPLE_WORKFLOW = {
    "name": "测试工作流",
    "description": "简单的 start -> end 工作流",
    "graph": {
        "nodes": [
            {
                "id": "start_1",
                "type": "start",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "开始",
                    "type": "start",
                    "config": {},
                    "inputs": [],
                    "outputs": [{"name": "output", "type": "object"}],
                    "enabled": True
                }
            },
            {
                "id": "end_1",
                "type": "end",
                "position": {"x": 400, "y": 100},
                "data": {
                    "label": "结束",
                    "type": "end",
                    "config": {"outputs": {}},
                    "inputs": [{"name": "input", "type": "object"}],
                    "outputs": [],
                    "enabled": True
                }
            }
        ],
        "edges": [
            {
                "id": "edge_1",
                "source": "start_1",
                "target": "end_1"
            }
        ]
    },
    "variables": {}
}


WORKFLOW_WITH_VARIABLE = {
    "name": "带变量工作流",
    "description": "Start -> Variable -> End",
    "graph": {
        "nodes": [
            {
                "id": "start_1",
                "type": "start",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "开始",
                    "type": "start",
                    "config": {},
                    "inputs": [],
                    "outputs": [{"name": "output", "type": "object"}],
                    "enabled": True
                }
            },
            {
                "id": "var_1",
                "type": "variable",
                "position": {"x": 250, "y": 100},
                "data": {
                    "label": "设置变量",
                    "type": "variable",
                    "config": {
                        "variables": [
                            {"name": "greeting", "value": "Hello World", "type": "string"}
                        ]
                    },
                    "inputs": [{"name": "input", "type": "object"}],
                    "outputs": [{"name": "output", "type": "object"}],
                    "enabled": True
                }
            },
            {
                "id": "end_1",
                "type": "end",
                "position": {"x": 400, "y": 100},
                "data": {
                    "label": "结束",
                    "type": "end",
                    "config": {"outputs": {"result": "{{var_1.greeting}}"}},
                    "inputs": [{"name": "input", "type": "object"}],
                    "outputs": [],
                    "enabled": True
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "start_1", "target": "var_1"},
            {"id": "e2", "source": "var_1", "target": "end_1"}
        ]
    },
    "variables": {}
}


WORKFLOW_WITH_CONDITION = {
    "name": "带条件工作流",
    "description": "Start -> Condition -> (true: Variable A / false: Variable B) -> End",
    "graph": {
        "nodes": [
            {
                "id": "start_1",
                "type": "start",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "开始",
                    "type": "start",
                    "config": {},
                    "inputs": [],
                    "outputs": [],
                    "enabled": True
                }
            },
            {
                "id": "cond_1",
                "type": "condition",
                "position": {"x": 250, "y": 100},
                "data": {
                    "label": "条件",
                    "type": "condition",
                    "config": {
                        "conditions": [
                            {
                                "variable": "input.flag",
                                "operator": "==",
                                "value": True
                            }
                        ]
                    },
                    "inputs": [],
                    "outputs": [],
                    "enabled": True
                }
            },
            {
                "id": "var_true",
                "type": "variable",
                "position": {"x": 400, "y": 0},
                "data": {
                    "label": "True分支",
                    "type": "variable",
                    "config": {
                        "variables": [
                            {"name": "result", "value": "TRUE_BRANCH", "type": "string"}
                        ]
                    },
                    "inputs": [],
                    "outputs": [],
                    "enabled": True
                }
            },
            {
                "id": "var_false",
                "type": "variable",
                "position": {"x": 400, "y": 200},
                "data": {
                    "label": "False分支",
                    "type": "variable",
                    "config": {
                        "variables": [
                            {"name": "result", "value": "FALSE_BRANCH", "type": "string"}
                        ]
                    },
                    "inputs": [],
                    "outputs": [],
                    "enabled": True
                }
            },
            {
                "id": "end_1",
                "type": "end",
                "position": {"x": 600, "y": 100},
                "data": {
                    "label": "结束",
                    "type": "end",
                    "config": {},
                    "inputs": [],
                    "outputs": [],
                    "enabled": True
                }
            }
        ],
        "edges": [
            {"id": "e1", "source": "start_1", "target": "cond_1"},
            {"id": "e2", "source": "cond_1", "target": "var_true", "label": "true"},
            {"id": "e3", "source": "cond_1", "target": "var_false", "label": "false"},
            {"id": "e4", "source": "var_true", "target": "end_1"},
            {"id": "e5", "source": "var_false", "target": "end_1"}
        ]
    },
    "variables": {}
}


@pytest.fixture
def created_workflow(client, auth_headers):
    """创建一个简单工作流并返回"""
    resp = client.post("/api/workflows", json=SIMPLE_WORKFLOW, headers=auth_headers)
    assert resp.status_code == 200, f"创建工作流失败: {resp.text}"
    return resp.json()

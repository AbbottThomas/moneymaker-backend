import sys
import os
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pytest

# 导入所有模型
from app.models.user import User
from app.models.forum import ForumCategory, ForumPost, ForumReply


@pytest.fixture(scope="module")
def setup_test(client):
    """设置测试环境"""
    # 先创建用户
    client.post(
        "/api/auth/register",
        json={
            "username": "testforumuser",
            "email": "testforum@example.com",
            "password": "testpassword"
        }
    )
    
    # 登录获取令牌
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "testforumuser",
            "password": "testpassword"
        }
    )
    token = login_response.json()["access_token"]
    
    # 创建一个测试分类
    client.post(
        "/api/forum/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Category",
            "description": "A test category"
        }
    )
    
    yield token


def test_create_category(setup_test, client):
    """测试创建论坛分类"""
    token = setup_test
    
    response = client.post(
        "/api/forum/categories",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "New Test Category",
            "description": "Another test category"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "New Test Category"
    assert data["description"] == "Another test category"


def test_get_categories(setup_test, client):
    """测试获取论坛分类列表"""
    response = client.get("/api/forum/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_create_post(setup_test, client):
    """测试创建帖子"""
    token = setup_test
    
    # 获取分类ID
    categories_response = client.get("/api/forum/categories")
    category_id = categories_response.json()[0]["id"]
    
    response = client.post(
        "/api/forum/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Post",
            "content": "This is a test post",
            "category_id": category_id
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Post"
    assert data["content"] == "This is a test post"
    assert data["author_username"] == "testforumuser"


def test_get_posts(setup_test, client):
    """测试获取帖子列表"""
    response = client.get("/api/forum/posts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_post(setup_test, client):
    """测试获取帖子详情"""
    token = setup_test
    
    # 获取分类ID
    categories_response = client.get("/api/forum/categories")
    category_id = categories_response.json()[0]["id"]
    
    # 创建一个帖子
    create_response = client.post(
        "/api/forum/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Post for Detail",
            "content": "This is a test post for detail view",
            "category_id": category_id
        }
    )
    post_id = create_response.json()["id"]
    
    # 获取帖子详情
    response = client.get(f"/api/forum/posts/{post_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == post_id
    assert data["title"] == "Test Post for Detail"


def test_create_reply(setup_test, client):
    """测试回复帖子"""
    token = setup_test
    
    # 获取分类ID
    categories_response = client.get("/api/forum/categories")
    category_id = categories_response.json()[0]["id"]
    
    # 创建一个帖子
    create_response = client.post(
        "/api/forum/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Post for Reply",
            "content": "This post will receive a reply",
            "category_id": category_id
        }
    )
    post_id = create_response.json()["id"]
    
    # 创建回复
    response = client.post(
        f"/api/forum/posts/{post_id}/replies",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "content": "This is a test reply"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["content"] == "This is a test reply"
    assert data["post_id"] == post_id
    assert data["author_username"] == "testforumuser"


def test_get_replies(setup_test, client):
    """测试获取帖子回复"""
    token = setup_test
    
    # 获取分类ID
    categories_response = client.get("/api/forum/categories")
    category_id = categories_response.json()[0]["id"]
    
    # 创建一个帖子
    create_response = client.post(
        "/api/forum/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Post for Replies",
            "content": "This post will have replies",
            "category_id": category_id
        }
    )
    post_id = create_response.json()["id"]
    
    # 创建回复
    client.post(
        f"/api/forum/posts/{post_id}/replies",
        headers={"Authorization": f"Bearer {token}"},
        json={"content": "Reply 1"}
    )
    client.post(
        f"/api/forum/posts/{post_id}/replies",
        headers={"Authorization": f"Bearer {token}"},
        json={"content": "Reply 2"}
    )
    
    # 获取回复列表
    response = client.get(f"/api/forum/posts/{post_id}/replies")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2

import sys
import os
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pytest

# 导入所有模型
from app.models.user import User
from app.models.blog import Blog


@pytest.fixture(scope="module")
def setup_test(client):
    """设置测试环境"""
    # 先创建用户
    client.post(
        "/api/auth/register",
        json={
            "username": "testbloguser",
            "email": "testblog@example.com",
            "password": "testpassword"
        }
    )
    
    # 登录获取令牌
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "testbloguser",
            "password": "testpassword"
        }
    )
    token = login_response.json()["access_token"]
    
    yield token


def test_create_blog(setup_test, client):
    """测试创建博客"""
    token = setup_test
    
    response = client.post(
        "/api/blogs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Blog Post",
            "content": "This is a test blog post content"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Blog Post"
    assert data["content"] == "This is a test blog post content"
    assert data["author_username"] == "testbloguser"


def test_get_blogs(setup_test, client):
    """测试获取博客列表"""
    response = client.get("/api/blogs")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_blog(setup_test, client):
    """测试获取博客详情"""
    token = setup_test
    
    # 先创建一个博客
    create_response = client.post(
        "/api/blogs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Blog for Detail",
            "content": "This is a test blog for detail view"
        }
    )
    blog_id = create_response.json()["id"]
    
    # 获取博客详情
    response = client.get(f"/api/blogs/{blog_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == blog_id
    assert data["title"] == "Test Blog for Detail"


def test_update_blog(setup_test, client):
    """测试更新博客"""
    token = setup_test
    
    # 先创建一个博客
    create_response = client.post(
        "/api/blogs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Blog for Update",
            "content": "Original content"
        }
    )
    blog_id = create_response.json()["id"]
    
    # 更新博客
    response = client.put(
        f"/api/blogs/{blog_id}",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Updated Test Blog",
            "content": "Updated content"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Test Blog"
    assert data["content"] == "Updated content"


def test_delete_blog(setup_test, client):
    """测试删除博客"""
    token = setup_test
    
    # 先创建一个博客
    create_response = client.post(
        "/api/blogs",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Test Blog for Delete",
            "content": "This blog will be deleted"
        }
    )
    blog_id = create_response.json()["id"]
    
    # 删除博客
    response = client.delete(
        f"/api/blogs/{blog_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    assert response.json()["message"] == "Blog deleted successfully"
    
    # 验证博客已删除
    get_response = client.get(f"/api/blogs/{blog_id}")
    assert get_response.status_code == 404

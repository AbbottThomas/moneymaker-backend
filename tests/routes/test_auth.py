import sys
import os
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import pytest

# 导入所有模型，确保表结构被创建
from app.models.user import User
from app.models.blog import Blog
from app.models.forum import ForumCategory, ForumPost, ForumReply
from app.models.chat import ChatRoom, ChatRoomMember, ChatMessage


def test_register(client):
    """测试用户注册"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert "id" in data


def test_login(client):
    """测试用户登录"""
    # 先注册用户
    client.post(
        "/api/auth/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "loginpassword"
        }
    )
    
    # 登录
    response = client.post(
        "/api/auth/login",
        data={
            "username": "loginuser",
            "password": "loginpassword"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_get_current_user(client):
    """测试获取当前用户信息"""
    # 注册用户
    client.post(
        "/api/auth/register",
        json={
            "username": "currentuser",
            "email": "current@example.com",
            "password": "currentpassword"
        }
    )
    
    # 登录获取令牌
    login_response = client.post(
        "/api/auth/login",
        data={
            "username": "currentuser",
            "password": "currentpassword"
        }
    )
    token = login_response.json()["access_token"]
    
    # 获取当前用户信息
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "currentuser"
    assert data["email"] == "current@example.com"

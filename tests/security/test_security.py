import sys
import os
import pytest

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(project_root)


class TestSecurity:
    def setup_method(self):
        """在每个测试方法前初始化"""
        self.user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword"
        }
        self.admin_data = {
            "username": "adminuser",
            "email": "admin@example.com",
            "password": "adminpassword"
        }

    def test_auth_endpoint_security(self, client):
        """测试认证端点的安全性"""
        # 测试未授权访问需要认证的端点
        response = client.get("/api/auth/me")
        assert response.status_code == 401
        
        # 测试使用无效token访问
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/auth/me", headers=headers)
        assert response.status_code == 401

    def test_blog_security(self, client):
        """测试博客功能的安全性"""
        # 注册测试用户
        client.post("/api/auth/register", json=self.user_data)
        
        # 登录获取token
        response = client.post("/api/auth/login", data={
            "username": self.user_data["username"],
            "password": self.user_data["password"]
        })
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 创建博客
        create_response = client.post(
            "/api/blogs",
            json={"title": "Test Blog", "content": "Test content"},
            headers=headers
        )
        blog_id = create_response.json()["id"]
        
        # 注册另一个用户
        other_user_data = {
            "username": "otheruser",
            "email": "other@example.com",
            "password": "otherpassword"
        }
        client.post("/api/auth/register", json=other_user_data)
        
        # 登录另一个用户
        other_response = client.post("/api/auth/login", data={
            "username": other_user_data["username"],
            "password": other_user_data["password"]
        })
        other_token = other_response.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}
        
        # 测试其他用户无法修改别人的博客
        update_response = client.put(
            f"/api/blogs/{blog_id}",
            json={"title": "Modified Title"},
            headers=other_headers
        )
        assert update_response.status_code == 403
        
        # 测试其他用户无法删除别人的博客
        delete_response = client.delete(f"/api/blogs/{blog_id}", headers=other_headers)
        assert delete_response.status_code == 403

    def test_forum_security(self, client):
        """测试论坛功能的安全性"""
        # 注册测试用户
        client.post("/api/auth/register", json=self.user_data)
        
        # 登录获取token
        response = client.post("/api/auth/login", data={
            "username": self.user_data["username"],
            "password": self.user_data["password"]
        })
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 创建分类
        category_response = client.post(
            "/api/forum/categories",
            json={"name": "Test Category Security", "description": "Test description for security test"},
            headers=headers
        )
        category_id = category_response.json()["id"]
        
        # 创建帖子
        post_response = client.post(
            "/api/forum/posts",
            json={"title": "Test Post", "content": "Test content", "category_id": category_id},
            headers=headers
        )
        post_id = post_response.json()["id"]
        
        # 注册另一个用户
        other_user_data = {
            "username": "otheruser",
            "email": "other@example.com",
            "password": "otherpassword"
        }
        client.post("/api/auth/register", json=other_user_data)
        
        # 登录另一个用户
        other_response = client.post("/api/auth/login", data={
            "username": other_user_data["username"],
            "password": other_user_data["password"]
        })
        other_token = other_response.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}
        
        # 测试其他用户无法修改别人的帖子
        update_response = client.put(
            f"/api/forum/posts/{post_id}",
            json={"title": "Modified Title"},
            headers=other_headers
        )
        assert update_response.status_code == 403
        
        # 测试其他用户无法删除别人的帖子
        delete_response = client.delete(f"/api/forum/posts/{post_id}", headers=other_headers)
        assert delete_response.status_code == 403

    def test_chat_security(self, client):
        """测试聊天功能的安全性"""
        # 注册测试用户
        client.post("/api/auth/register", json=self.user_data)
        
        # 登录获取token
        response = client.post("/api/auth/login", data={
            "username": self.user_data["username"],
            "password": self.user_data["password"]
        })
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 创建聊天室
        room_response = client.post(
            "/api/chat/rooms",
            json={"name": "Test Room", "is_private": False},
            headers=headers
        )
        room_id = room_response.json()["id"]
        
        # 注册另一个用户
        other_user_data = {
            "username": "otheruser",
            "email": "other@example.com",
            "password": "otherpassword"
        }
        client.post("/api/auth/register", json=other_user_data)
        
        # 登录另一个用户
        other_response = client.post("/api/auth/login", data={
            "username": other_user_data["username"],
            "password": other_user_data["password"]
        })
        other_token = other_response.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}
        
        # 测试未加入聊天室的用户无法发送消息
        message_response = client.post(
            f"/api/chat/rooms/{room_id}/messages",
            json={"content": "Test message"},
            headers=other_headers
        )
        assert message_response.status_code == 403
        
        # 测试未加入聊天室的用户无法获取消息
        get_messages_response = client.get(f"/api/chat/rooms/{room_id}/messages", headers=other_headers)
        assert get_messages_response.status_code == 403

    def test_input_validation(self, client):
        """测试输入验证"""
        # 测试注册时的输入验证
        # 测试密码为空
        invalid_user_data = {
            "username": "testuser2",
            "email": "test2@example.com",
            "password": ""
        }
        response = client.post("/api/auth/register", json=invalid_user_data)
        assert response.status_code == 422
        
        # 测试邮箱格式不正确
        invalid_email_data = {
            "username": "testuser3",
            "email": "invalid-email",
            "password": "testpassword"
        }
        response = client.post("/api/auth/register", json=invalid_email_data)
        assert response.status_code == 422
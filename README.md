# MoneyMaker Backend

一个基于 FastAPI 的后端服务，提供博客、论坛和聊天功能。

## 功能特性

- **用户认证**：注册、登录、获取当前用户信息
- **博客系统**：创建、获取、更新、删除博客
- **论坛系统**：分类管理、帖子管理、回复管理
- **聊天系统**：聊天室管理、消息发送、实时通信（Socket.IO）
- **安全性**：JWT 认证、密码加密、权限控制
- **数据库**：PostgreSQL 数据库，使用 SQLAlchemy ORM

## 技术栈

- **Python 3.12**
- **FastAPI**：Web 框架
- **SQLAlchemy**：ORM
- **PostgreSQL**：数据库
- **Socket.IO**：实时通信
- **JWT**：认证
- **Pydantic**：数据验证
- **Pixi**：依赖管理

## 项目结构

```
backend/
├── app/
│   ├── config/          # 配置文件
│   ├── models/          # 数据模型
│   ├── routes/          # API 路由
│   ├── services/        # 业务逻辑
│   │   ├── blog/        # 博客服务
│   │   ├── chat/        # 聊天服务
│   │   └── forum/       # 论坛服务
│   └── utils/           # 工具函数
├── tests/               # 测试文件
│   ├── routes/          # 路由测试
│   ├── services/        # 服务测试
│   └── security/        # 安全测试
├── main.py              # 应用入口
├── pixi.toml            # 依赖配置
└── README.md            # 项目文档
```

## 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **安装依赖**
   ```bash
   pixi install
   ```

3. **配置数据库**
   - 确保 PostgreSQL 数据库已运行
   - 数据库名称：`moneymaker`
   - 用户名：`admin`
   - 密码：`password`
   - 端口：`5432`

4. **运行应用**
   ```bash
   pixi run start
   ```

## API 文档

启动应用后，可以访问以下地址查看 API 文档：
- **Swagger UI**：http://localhost:8000/docs
- **ReDoc**：http://localhost:8000/redoc

## 主要 API 端点

### 认证
- `POST /api/auth/register`：注册新用户
- `POST /api/auth/login`：用户登录
- `GET /api/auth/me`：获取当前用户信息

### 博客
- `POST /api/blogs`：创建博客
- `GET /api/blogs`：获取博客列表
- `GET /api/blogs/{blog_id}`：获取博客详情
- `PUT /api/blogs/{blog_id}`：更新博客
- `DELETE /api/blogs/{blog_id}`：删除博客

### 论坛
- `POST /api/forum/categories`：创建分类
- `GET /api/forum/categories`：获取分类列表
- `POST /api/forum/posts`：创建帖子
- `GET /api/forum/posts`：获取帖子列表
- `GET /api/forum/posts/{post_id}`：获取帖子详情
- `PUT /api/forum/posts/{post_id}`：更新帖子
- `DELETE /api/forum/posts/{post_id}`：删除帖子
- `POST /api/forum/posts/{post_id}/replies`：回复帖子
- `GET /api/forum/posts/{post_id}/replies`：获取帖子回复

### 聊天
- `POST /api/chat/rooms`：创建聊天室
- `GET /api/chat/rooms`：获取用户加入的聊天室
- `POST /api/chat/rooms/{room_id}/join`：加入聊天室
- `GET /api/chat/rooms/{room_id}/messages`：获取聊天室消息
- `POST /api/chat/rooms/{room_id}/messages`：发送消息

## Socket.IO 事件

- `connect`：客户端连接
- `disconnect`：客户端断开连接
- `join_room`：加入聊天室
- `leave_room`：离开聊天室
- `send_message`：发送消息
- `new_message`：接收新消息

## 运行测试

```bash
pixi run python -m pytest tests/ -v
```

## 部署

1. **构建应用**
   ```bash
   # 构建生产环境依赖
   pixi install --production
   ```

2. **启动应用**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## 注意事项

- 确保 PostgreSQL 数据库已正确配置
- 生产环境中应使用环境变量配置敏感信息
- 定期备份数据库
- 监控应用运行状态

## 许可证

MIT License

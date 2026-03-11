import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# 导入所有模型
from app.models.user import User
from app.models.blog import Blog
from app.models.forum import ForumCategory, ForumPost, ForumReply
from app.models.chat import ChatRoom, ChatRoomMember, ChatMessage

# 导入数据库配置
from app.config.database import Base, engine

print("开始创建数据库表结构...")
print(f"使用的数据库引擎: {engine}")
print(f"Base.metadata 包含的表: {Base.metadata.tables.keys()}")

# 创建表结构
Base.metadata.create_all(bind=engine)

print("数据库表结构创建完成！")

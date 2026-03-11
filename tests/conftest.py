import sys
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入所有模型
from app.models.user import User
from app.models.blog import Blog
from app.models.forum import ForumCategory, ForumPost, ForumReply
from app.models.chat import ChatRoom, ChatRoomMember, ChatMessage

# 导入数据库配置
from app.config.database import Base, get_db
from main import app

# 测试数据库配置
TEST_DATABASE_URL = "postgresql://admin:password@localhost:5432/moneymaker"

# 创建测试数据库引擎
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """在测试会话开始前创建表结构"""
    # 创建表结构
    Base.metadata.create_all(bind=engine)
    yield
    # 测试会话结束后清理数据
    # 注意：这里只清理数据，不删除表结构，以便后续测试可以继续使用
    db = TestingSessionLocal()
    try:
        # 按照依赖关系顺序删除数据
        db.query(ChatMessage).delete()
        db.query(ChatRoomMember).delete()
        db.query(ChatRoom).delete()
        db.query(ForumReply).delete()
        db.query(ForumPost).delete()
        db.query(ForumCategory).delete()
        db.query(Blog).delete()
        db.query(User).delete()
        db.commit()
    finally:
        db.close()


@pytest.fixture
def db_session():
    """创建一个数据库会话"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def client():
    """创建测试客户端"""
    # 覆盖依赖项
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    
    from fastapi.testclient import TestClient
    yield TestClient(app)
    
    # 恢复依赖项
    del app.dependency_overrides[get_db]

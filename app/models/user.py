from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.config.database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # 关系
    blogs = relationship("Blog", back_populates="author")
    forum_posts = relationship("ForumPost", back_populates="author")
    forum_replies = relationship("ForumReply", back_populates="author")
    chat_messages = relationship("ChatMessage", back_populates="sender")
    chat_room_members = relationship("ChatRoomMember", back_populates="user")

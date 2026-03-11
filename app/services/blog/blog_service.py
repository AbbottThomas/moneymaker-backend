from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.blog import Blog
from app.models.user import User


class BlogService:
    @staticmethod
    def create_blog(db: Session, title: str, content: str, author_id: int) -> Blog:
        """创建新博客"""
        db_blog = Blog(
            title=title,
            content=content,
            author_id=author_id
        )
        db.add(db_blog)
        db.commit()
        db.refresh(db_blog)
        return db_blog

    @staticmethod
    def get_blogs(db: Session, skip: int = 0, limit: int = 10) -> List[Blog]:
        """获取博客列表"""
        return db.query(Blog).offset(skip).limit(limit).all()

    @staticmethod
    def get_blog(db: Session, blog_id: int) -> Optional[Blog]:
        """获取博客详情"""
        return db.query(Blog).filter(Blog.id == blog_id).first()

    @staticmethod
    def update_blog(db: Session, blog_id: int, title: Optional[str] = None, content: Optional[str] = None) -> Optional[Blog]:
        """更新博客"""
        blog = db.query(Blog).filter(Blog.id == blog_id).first()
        if not blog:
            return None

        if title is not None:
            blog.title = title
        if content is not None:
            blog.content = content

        db.commit()
        db.refresh(blog)
        return blog

    @staticmethod
    def delete_blog(db: Session, blog_id: int) -> bool:
        """删除博客"""
        blog = db.query(Blog).filter(Blog.id == blog_id).first()
        if not blog:
            return False

        db.delete(blog)
        db.commit()
        return True

    @staticmethod
    def check_blog_ownership(db: Session, blog_id: int, user_id: int) -> bool:
        """检查博客所有权"""
        blog = db.query(Blog).filter(Blog.id == blog_id).first()
        if not blog:
            return False
        return blog.author_id == user_id
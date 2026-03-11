from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.forum import ForumCategory, ForumPost, ForumReply


class ForumService:
    @staticmethod
    def create_category(db: Session, name: str, description: Optional[str] = None) -> ForumCategory:
        """创建论坛分类"""
        db_category = ForumCategory(
            name=name,
            description=description
        )
        db.add(db_category)
        db.commit()
        db.refresh(db_category)
        return db_category

    @staticmethod
    def get_categories(db: Session) -> List[ForumCategory]:
        """获取论坛分类列表"""
        return db.query(ForumCategory).all()

    @staticmethod
    def get_category(db: Session, category_id: int) -> Optional[ForumCategory]:
        """获取分类详情"""
        return db.query(ForumCategory).filter(ForumCategory.id == category_id).first()

    @staticmethod
    def create_post(db: Session, title: str, content: str, category_id: int, author_id: int) -> ForumPost:
        """创建新帖子"""
        db_post = ForumPost(
            title=title,
            content=content,
            category_id=category_id,
            author_id=author_id
        )
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        return db_post

    @staticmethod
    def get_posts(db: Session, category_id: Optional[int] = None, skip: int = 0, limit: int = 10) -> List[ForumPost]:
        """获取帖子列表"""
        query = db.query(ForumPost)
        if category_id:
            query = query.filter(ForumPost.category_id == category_id)
        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_post(db: Session, post_id: int) -> Optional[ForumPost]:
        """获取帖子详情"""
        return db.query(ForumPost).filter(ForumPost.id == post_id).first()

    @staticmethod
    def update_post(db: Session, post_id: int, title: Optional[str] = None, content: Optional[str] = None, category_id: Optional[int] = None) -> Optional[ForumPost]:
        """更新帖子"""
        post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
        if not post:
            return None

        if title is not None:
            post.title = title
        if content is not None:
            post.content = content
        if category_id is not None:
            post.category_id = category_id

        db.commit()
        db.refresh(post)
        return post

    @staticmethod
    def delete_post(db: Session, post_id: int) -> bool:
        """删除帖子"""
        post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
        if not post:
            return False

        # 删除帖子的所有回复
        db.query(ForumReply).filter(ForumReply.post_id == post_id).delete()
        db.delete(post)
        db.commit()
        return True

    @staticmethod
    def check_post_ownership(db: Session, post_id: int, user_id: int) -> bool:
        """检查帖子所有权"""
        post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
        if not post:
            return False
        return post.author_id == user_id

    @staticmethod
    def create_reply(db: Session, content: str, post_id: int, author_id: int) -> ForumReply:
        """创建回复"""
        db_reply = ForumReply(
            content=content,
            post_id=post_id,
            author_id=author_id
        )
        db.add(db_reply)
        db.commit()
        db.refresh(db_reply)
        return db_reply

    @staticmethod
    def get_replies(db: Session, post_id: int, skip: int = 0, limit: int = 20) -> List[ForumReply]:
        """获取帖子回复"""
        return db.query(ForumReply).filter(ForumReply.post_id == post_id).offset(skip).limit(limit).all()

    @staticmethod
    def check_reply_ownership(db: Session, reply_id: int, user_id: int) -> bool:
        """检查回复所有权"""
        reply = db.query(ForumReply).filter(ForumReply.id == reply_id).first()
        if not reply:
            return False
        return reply.author_id == user_id
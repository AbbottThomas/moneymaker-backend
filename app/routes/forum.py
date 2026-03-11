from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.models.user import User
from app.services.forum.forum_service import ForumService
from app.utils.dependencies import get_current_active_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/forum", tags=["论坛"])


# 数据模型
class CategoryCreate(BaseModel):
    name: str
    description: str | None = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    class Config:
        from_attributes = True


class PostCreate(BaseModel):
    title: str
    content: str
    category_id: int


class PostUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    category_id: int | None = None


class PostResponse(BaseModel):
    id: int
    title: str
    content: str
    category_id: int
    category_name: str
    author_id: int
    author_username: str

    class Config:
        from_attributes = True


class ReplyCreate(BaseModel):
    content: str


class ReplyResponse(BaseModel):
    id: int
    content: str
    post_id: int
    author_id: int
    author_username: str

    class Config:
        from_attributes = True


# 分类相关路由
@router.post("/categories", response_model=CategoryResponse)
async def create_category(
    category: CategoryCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """创建论坛分类"""
    # 检查分类是否已存在
    existing_categories = ForumService.get_categories(db=db)
    if any(cat.name == category.name for cat in existing_categories):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category already exists"
        )
    
    db_category = ForumService.create_category(
        db=db,
        name=category.name,
        description=category.description
    )
    
    return CategoryResponse(
        id=db_category.id,
        name=db_category.name,
        description=db_category.description
    )


@router.get("/categories", response_model=List[CategoryResponse])
async def get_categories(db: Session = Depends(get_db)):
    """获取论坛分类列表"""
    categories = ForumService.get_categories(db=db)
    return categories


# 帖子相关路由
@router.post("/posts", response_model=PostResponse)
async def create_post(
    post: PostCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """创建新帖子"""
    # 检查分类是否存在
    category = ForumService.get_category(db=db, category_id=post.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    db_post = ForumService.create_post(
        db=db,
        title=post.title,
        content=post.content,
        category_id=post.category_id,
        author_id=current_user.id
    )
    
    return PostResponse(
        id=db_post.id,
        title=db_post.title,
        content=db_post.content,
        category_id=db_post.category_id,
        category_name=category.name,
        author_id=db_post.author_id,
        author_username=current_user.username
    )


@router.get("/posts", response_model=List[PostResponse])
async def get_posts(
    category_id: int | None = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """获取帖子列表"""
    posts = ForumService.get_posts(
        db=db,
        category_id=category_id,
        skip=skip,
        limit=limit
    )
    
    return [
        PostResponse(
            id=post.id,
            title=post.title,
            content=post.content,
            category_id=post.category_id,
            category_name=post.category.name,
            author_id=post.author_id,
            author_username=post.author.username
        )
        for post in posts
    ]


@router.get("/posts/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    """获取帖子详情"""
    post = ForumService.get_post(db=db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        category_id=post.category_id,
        category_name=post.category.name,
        author_id=post.author_id,
        author_username=post.author.username
    )


@router.put("/posts/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: int,
    post_update: PostUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """更新帖子"""
    # 检查权限
    if not ForumService.check_post_ownership(db=db, post_id=post_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this post"
        )
    
    # 检查分类是否存在
    if post_update.category_id:
        category = ForumService.get_category(db=db, category_id=post_update.category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found"
            )
    
    # 更新帖子
    post = ForumService.update_post(
        db=db,
        post_id=post_id,
        title=post_update.title,
        content=post_update.content,
        category_id=post_update.category_id
    )
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        category_id=post.category_id,
        category_name=post.category.name,
        author_id=post.author_id,
        author_username=current_user.username
    )


@router.delete("/posts/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """删除帖子"""
    # 检查权限
    if not ForumService.check_post_ownership(db=db, post_id=post_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this post"
        )
    
    # 删除帖子
    success = ForumService.delete_post(db=db, post_id=post_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    return {"message": "Post deleted successfully"}


# 回复相关路由
@router.post("/posts/{post_id}/replies", response_model=ReplyResponse)
async def create_reply(
    post_id: int,
    reply: ReplyCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """回复帖子"""
    # 检查帖子是否存在
    post = ForumService.get_post(db=db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    db_reply = ForumService.create_reply(
        db=db,
        content=reply.content,
        post_id=post_id,
        author_id=current_user.id
    )
    
    return ReplyResponse(
        id=db_reply.id,
        content=db_reply.content,
        post_id=db_reply.post_id,
        author_id=db_reply.author_id,
        author_username=current_user.username
    )


@router.get("/posts/{post_id}/replies", response_model=List[ReplyResponse])
async def get_replies(
    post_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取帖子回复"""
    # 检查帖子是否存在
    post = ForumService.get_post(db=db, post_id=post_id)
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )
    
    replies = ForumService.get_replies(db=db, post_id=post_id, skip=skip, limit=limit)
    
    return [
        ReplyResponse(
            id=reply.id,
            content=reply.content,
            post_id=reply.post_id,
            author_id=reply.author_id,
            author_username=reply.author.username
        )
        for reply in replies
    ]

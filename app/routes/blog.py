from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.models.user import User
from app.services.blog.blog_service import BlogService
from app.utils.dependencies import get_current_active_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/blogs", tags=["博客"])


# 数据模型
class BlogCreate(BaseModel):
    title: str
    content: str


class BlogUpdate(BaseModel):
    title: str | None = None
    content: str | None = None


class BlogResponse(BaseModel):
    id: int
    title: str
    content: str
    author_id: int
    author_username: str

    class Config:
        from_attributes = True


@router.post("", response_model=BlogResponse)
async def create_blog(
    blog: BlogCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """创建新博客"""
    db_blog = BlogService.create_blog(
        db=db,
        title=blog.title,
        content=blog.content,
        author_id=current_user.id
    )
    
    return BlogResponse(
        id=db_blog.id,
        title=db_blog.title,
        content=db_blog.content,
        author_id=db_blog.author_id,
        author_username=current_user.username
    )


@router.get("", response_model=List[BlogResponse])
async def get_blogs(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """获取博客列表"""
    blogs = BlogService.get_blogs(db=db, skip=skip, limit=limit)
    
    return [
        BlogResponse(
            id=blog.id,
            title=blog.title,
            content=blog.content,
            author_id=blog.author_id,
            author_username=blog.author.username
        )
        for blog in blogs
    ]


@router.get("/{blog_id}", response_model=BlogResponse)
async def get_blog(
    blog_id: int,
    db: Session = Depends(get_db)
):
    """获取博客详情"""
    blog = BlogService.get_blog(db=db, blog_id=blog_id)
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    return BlogResponse(
        id=blog.id,
        title=blog.title,
        content=blog.content,
        author_id=blog.author_id,
        author_username=blog.author.username
    )


@router.put("/{blog_id}", response_model=BlogResponse)
async def update_blog(
    blog_id: int,
    blog_update: BlogUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """更新博客"""
    # 检查权限
    if not BlogService.check_blog_ownership(db=db, blog_id=blog_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to update this blog"
        )
    
    # 更新博客
    blog = BlogService.update_blog(
        db=db,
        blog_id=blog_id,
        title=blog_update.title,
        content=blog_update.content
    )
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    return BlogResponse(
        id=blog.id,
        title=blog.title,
        content=blog.content,
        author_id=blog.author_id,
        author_username=current_user.username
    )


@router.delete("/{blog_id}")
async def delete_blog(
    blog_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """删除博客"""
    # 检查权限
    if not BlogService.check_blog_ownership(db=db, blog_id=blog_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this blog"
        )
    
    # 删除博客
    success = BlogService.delete_blog(db=db, blog_id=blog_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    return {"message": "Blog deleted successfully"}

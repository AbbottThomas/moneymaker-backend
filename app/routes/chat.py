from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.models.user import User
from app.services.chat.chat_service import ChatService
from app.utils.dependencies import get_current_active_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/chat", tags=["聊天"])


# 数据模型
class RoomCreate(BaseModel):
    name: str
    is_private: bool = False


class RoomResponse(BaseModel):
    id: int
    name: str
    is_private: bool
    member_count: int

    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    content: str


class MessageResponse(BaseModel):
    id: int
    room_id: int
    sender_id: int
    sender_username: str
    content: str

    class Config:
        from_attributes = True


@router.post("/rooms", response_model=RoomResponse)
async def create_room(
    room: RoomCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """创建聊天室"""
    # 创建聊天室
    db_room = ChatService.create_room(
        db=db,
        name=room.name,
        is_private=room.is_private
    )
    
    # 将创建者加入聊天室
    ChatService.join_room(db=db, room_id=db_room.id, user_id=current_user.id)
    
    return RoomResponse(
        id=db_room.id,
        name=db_room.name,
        is_private=db_room.is_private,
        member_count=1
    )


@router.get("/rooms", response_model=List[RoomResponse])
async def get_rooms(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取用户加入的聊天室"""
    # 获取用户加入的聊天室
    rooms = ChatService.get_rooms(db=db, user_id=current_user.id)
    
    return [
        RoomResponse(
            id=room.id,
            name=room.name,
            is_private=room.is_private,
            member_count=len(room.members)
        )
        for room in rooms
    ]


@router.post("/rooms/{room_id}/join")
async def join_room(
    room_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """加入聊天室"""
    # 检查聊天室是否存在
    room = ChatService.get_room(db=db, room_id=room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found"
        )
    
    # 检查用户是否已加入
    if ChatService.check_room_membership(db=db, room_id=room_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already a member of this room"
        )
    
    # 加入聊天室
    success = ChatService.join_room(db=db, room_id=room_id, user_id=current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to join room"
        )
    
    return {"message": "Joined room successfully"}


@router.get("/rooms/{room_id}/messages", response_model=List[MessageResponse])
async def get_room_messages(
    room_id: int,
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取聊天室消息"""
    # 检查用户是否是聊天室成员
    if not ChatService.check_room_membership(db=db, room_id=room_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this room"
        )
    
    # 获取消息
    messages = ChatService.get_room_messages(db=db, room_id=room_id, skip=skip, limit=limit)
    
    # 反转顺序，使最早的消息在前
    messages.reverse()
    
    return [
        MessageResponse(
            id=message.id,
            room_id=message.room_id,
            sender_id=message.sender_id,
            sender_username=message.sender.username,
            content=message.content
        )
        for message in messages
    ]


@router.post("/rooms/{room_id}/messages", response_model=MessageResponse)
async def send_message(
    room_id: int,
    message: MessageCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """发送消息"""
    # 检查用户是否是聊天室成员
    if not ChatService.check_room_membership(db=db, room_id=room_id, user_id=current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a member of this room"
        )
    
    # 创建消息
    db_message = await ChatService.send_message(
        db=db,
        room_id=room_id,
        sender_id=current_user.id,
        content=message.content
    )
    
    return MessageResponse(
        id=db_message.id,
        room_id=db_message.room_id,
        sender_id=db_message.sender_id,
        sender_username=current_user.username,
        content=db_message.content
    )

from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.chat import ChatRoom, ChatRoomMember, ChatMessage
from app.services.chat.socketio_service import sio


class ChatService:
    @staticmethod
    def create_room(db: Session, name: str, is_private: bool = False) -> ChatRoom:
        """创建聊天室"""
        db_room = ChatRoom(
            name=name,
            is_private=is_private
        )
        db.add(db_room)
        db.commit()
        db.refresh(db_room)
        return db_room

    @staticmethod
    def get_rooms(db: Session, user_id: int) -> List[ChatRoom]:
        """获取用户加入的聊天室"""
        room_members = db.query(ChatRoomMember).filter(ChatRoomMember.user_id == user_id).all()
        room_ids = [member.room_id for member in room_members]
        return db.query(ChatRoom).filter(ChatRoom.id.in_(room_ids)).all()

    @staticmethod
    def get_room(db: Session, room_id: int) -> Optional[ChatRoom]:
        """获取聊天室详情"""
        return db.query(ChatRoom).filter(ChatRoom.id == room_id).first()

    @staticmethod
    def join_room(db: Session, room_id: int, user_id: int) -> bool:
        """加入聊天室"""
        # 检查用户是否已加入
        existing_member = db.query(ChatRoomMember).filter(
            ChatRoomMember.room_id == room_id,
            ChatRoomMember.user_id == user_id
        ).first()

        if existing_member:
            return False

        # 加入聊天室
        member = ChatRoomMember(
            room_id=room_id,
            user_id=user_id
        )
        db.add(member)
        db.commit()
        return True

    @staticmethod
    def leave_room(db: Session, room_id: int, user_id: int) -> bool:
        """离开聊天室"""
        member = db.query(ChatRoomMember).filter(
            ChatRoomMember.room_id == room_id,
            ChatRoomMember.user_id == user_id
        ).first()

        if not member:
            return False

        db.delete(member)
        db.commit()
        return True

    @staticmethod
    def check_room_membership(db: Session, room_id: int, user_id: int) -> bool:
        """检查用户是否是聊天室成员"""
        member = db.query(ChatRoomMember).filter(
            ChatRoomMember.room_id == room_id,
            ChatRoomMember.user_id == user_id
        ).first()
        return member is not None

    @staticmethod
    def get_room_members(db: Session, room_id: int) -> List[ChatRoomMember]:
        """获取聊天室成员"""
        return db.query(ChatRoomMember).filter(ChatRoomMember.room_id == room_id).all()

    @staticmethod
    async def send_message(db: Session, room_id: int, sender_id: int, content: str) -> ChatMessage:
        """发送消息"""
        db_message = ChatMessage(
            room_id=room_id,
            sender_id=sender_id,
            content=content
        )
        db.add(db_message)
        db.commit()
        db.refresh(db_message)
        
        # 通过 Socket.IO 广播消息
        await sio.emit('new_message', {
            'room_id': room_id,
            'sender_id': sender_id,
            'message': content,
            'message_id': db_message.id
        }, room=f"room_{room_id}")
        
        return db_message

    @staticmethod
    def get_room_messages(db: Session, room_id: int, skip: int = 0, limit: int = 50) -> List[ChatMessage]:
        """获取聊天室消息"""
        return db.query(ChatMessage).filter(
            ChatMessage.room_id == room_id
        ).order_by(ChatMessage.created_at.desc()).offset(skip).limit(limit).all()

    @staticmethod
    def get_message(db: Session, message_id: int) -> Optional[ChatMessage]:
        """获取消息详情"""
        return db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
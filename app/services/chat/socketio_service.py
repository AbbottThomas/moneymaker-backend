import socketio
from app.config.settings import settings

# 创建 Socket.IO 服务器
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=settings.BACKEND_CORS_ORIGINS
)

# 创建 ASGI 应用
sio_app = socketio.ASGIApp(sio, socketio_path='/socket.io')

# Socket.IO 事件处理
@sio.event
async def connect(sid, environ, auth):
    print(f"Client connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")

@sio.event
async def join_room(sid, data):
    room_id = data.get('room_id')
    if room_id:
        await sio.enter_room(sid, f"room_{room_id}")
        print(f"Client {sid} joined room {room_id}")

@sio.event
async def leave_room(sid, data):
    room_id = data.get('room_id')
    if room_id:
        await sio.leave_room(sid, f"room_{room_id}")
        print(f"Client {sid} left room {room_id}")

@sio.event
async def send_message(sid, data):
    room_id = data.get('room_id')
    message = data.get('message')
    sender_id = data.get('sender_id')
    if room_id and message and sender_id:
        await sio.emit('new_message', {
            'room_id': room_id,
            'sender_id': sender_id,
            'message': message
        }, room=f"room_{room_id}")
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, blog, forum, chat
from app.config.settings import settings
from app.services.chat.socketio_service import sio, sio_app
import uvicorn

app = FastAPI(
    title="MoneyMaker Backend",
    description="博客、论坛和聊天功能的后端服务",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(blog.router)
app.include_router(forum.router)
app.include_router(chat.router)

# 挂载 Socket.IO 应用
app.mount("/socket.io", sio_app)

@app.get("/")
def read_root():
    return {"message": "MoneyMaker Backend API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

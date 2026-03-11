import sys
import os
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.config.database import Base, engine
from app.models import *  # 导入所有模型

print("正在创建数据库表结构...")
Base.metadata.create_all(bind=engine)
print("数据库表结构创建完成！")

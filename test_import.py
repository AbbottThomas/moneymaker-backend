import sys
import os

# 打印当前目录和Python路径
print(f"当前目录: {os.getcwd()}")
print(f"Python路径: {sys.path}")

# 尝试导入
print("\n尝试导入app模块...")
try:
    import app
    print("✓ 成功导入app模块")
    print(f"app模块路径: {app.__file__}")
except ImportError as e:
    print(f"✗ 导入app模块失败: {e}")

print("\n尝试导入app.main...")
try:
    from app import main
    print("✓ 成功导入app.main")
    print(f"main模块路径: {main.__file__}")
except ImportError as e:
    print(f"✗ 导入app.main失败: {e}")

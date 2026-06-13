import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

print("Python 路径:", sys.executable)
print("工作目录:", os.getcwd())
print("\n")

print("=== 测试 1: 加载 .env 文件 ===")
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ .env 文件加载成功")
    print("  JWT_SECRET:", os.getenv("JWT_SECRET", "未设置")[:20], "...")
    print("  DATABASE_URL:", os.getenv("DATABASE_URL", "未设置"))
except Exception as e:
    print(f"✗ 失败: {e}")

print("\n=== 测试 2: 导入基础设施模块 ===")
try:
    from infrastructure.database import db_instance, init_database
    print("✓ 数据库模块导入成功")
except Exception as e:
    print(f"✗ 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n=== 测试 3: 初始化数据库 ===")
try:
    init_database()
    print("✓ 数据库初始化成功")
except Exception as e:
    print(f"✗ 失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n=== 测试 4: 测试 ConversationManager ===")
try:
    from utils.conversation import ConversationManager
    cm = ConversationManager()
    print("✓ ConversationManager 创建成功")
    
    # 测试创建会话
    conv_id = cm.create("1")
    print(f"✓ 会话创建成功: {conv_id}")
    
    # 测试获取会话
    conv = cm.get_conversation(conv_id)
    print(f"✓ 会话获取成功: {conv}")
    
    # 测试删除会话
    cm.delete(conv_id)
    print(f"✓ 会话删除成功")
except Exception as e:
    print(f"✗ 失败: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试 5: 导入主应用 ===")
try:
    from main import app
    print("✓ FastAPI 应用导入成功")
except Exception as e:
    print(f"✗ 失败: {e}")
    import traceback
    traceback.print_exc()

print("\n=== 测试完成 ===")

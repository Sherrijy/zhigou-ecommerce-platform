import bcrypt
import os
os.chdir(r"E:\code\trae\shop-service\shop-service")
import sys
sys.path.insert(0, r"E:\code\trae\shop-service\shop-service")

# 已知哈希
hash_val = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyWz2uH2Y2Uu"

print("Testing admin123...")
try:
    result = bcrypt.checkpw(b"admin123", hash_val.encode("utf-8"))
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")

print("\nTesting 123456...")
try:
    result = bcrypt.checkpw(b"123456", hash_val.encode("utf-8"))
    print(f"Result: {result}")
except Exception as e:
    print(f"Error: {e}")

# 生成新哈希
print("\nGenerating new hash for admin123...")
new_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt())
print(f"New hash: {new_hash.decode('utf-8')}")
print(f"Verifying: {bcrypt.checkpw(b'admin123', new_hash)}")

import bcrypt

# 已知的哈希值
hashed = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyWz2uH2Y2Uu"

# 测试密码
passwords = ["admin123", "123456", "password"]

print("="*60)
print("测试密码验证")
print("="*60)

for pwd in passwords:
    try:
        ok = bcrypt.checkpw(pwd.encode('utf-8'), hashed.encode('utf-8'))
        print(f"密码 '{pwd}': {'✅ 正确' if ok else '❌ 错误'}")
    except Exception as e:
        print(f"密码 '{pwd}': 错误 - {str(e)}")

print("\n现在生成 admin123 的新哈希值：")
new_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode('utf-8')
print(f"新哈希: {new_hash}")
print(f"验证新哈希: {bcrypt.checkpw(b'admin123', new_hash.encode('utf-8'))}")

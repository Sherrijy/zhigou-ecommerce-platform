import bcrypt

# 生成 admin123 的 bcrypt 哈希
pwd = b"admin123"
salt = bcrypt.gensalt()
hashed = bcrypt.hashpw(pwd, salt)

print(f"密码: admin123")
print(f"生成的哈希: {hashed.decode('utf-8')}")

# 验证
print(f"验证: {bcrypt.checkpw(pwd, hashed)}")

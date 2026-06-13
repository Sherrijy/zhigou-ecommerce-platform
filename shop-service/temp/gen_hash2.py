import bcrypt
import json

# 生成 admin123 的 bcrypt 哈希
pwd = b"admin123"

# 生成多个哈希，选一个保存
print("Generating bcrypt hashes for 'admin123':")
print("="*70)
for i in range(3):
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd, salt)
    print(f"Hash {i+1}: {hashed.decode('utf-8')}")
    print(f"Verify: {bcrypt.checkpw(pwd, hashed)}")
    print()

print("="*70)
print("\nNow let's write the first one to a file:")

final_hash = bcrypt.hashpw(pwd, bcrypt.gensalt()).decode('utf-8')
print(f"Final hash: {final_hash}")
print(f"Verification: {bcrypt.checkpw(pwd, final_hash.encode('utf-8'))}")

with open("hash.txt", "w") as f:
    f.write(final_hash)

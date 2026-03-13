"""
运行此脚本重置测试账号密码
用法: python reset_passwords.py
"""
import pyodbc
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 生成正确的哈希值
admin_hash = pwd_context.hash("admin123")
test_hash = pwd_context.hash("test123456")

print("生成哈希值完成，正在连接数据库...")

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=RailwayTicket;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

# 检查用户是否存在
cursor.execute("SELECT COUNT(*) FROM Users")
count = cursor.fetchone()[0]
print(f"Users 表当前有 {count} 条记录")

if count == 0:
    # 用户不存在，插入
    cursor.execute("""
        INSERT INTO Users(username, email, phone, hashed_password, id_card, real_name, is_admin)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, ('admin', 'admin@rail.cn', '13800000000', admin_hash, '110101199001011234', '管理员', 1))

    cursor.execute("""
        INSERT INTO Users(username, email, phone, hashed_password, id_card, real_name, is_admin)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, ('testuser', 'test@rail.cn', '13900000001', test_hash, '310101199505051234', '张三', 0))

    print("已插入 admin 和 testuser 账号")
else:
    # 用户存在，更新密码
    cursor.execute("UPDATE Users SET hashed_password=? WHERE username=?", (admin_hash, 'admin'))
    cursor.execute("UPDATE Users SET hashed_password=? WHERE username=?", (test_hash, 'testuser'))
    print("已更新 admin 和 testuser 的密码")

conn.commit()
cursor.close()
conn.close()

print("\n完成！测试账号：")
print("  admin     / admin123")
print("  testuser  / test123456")

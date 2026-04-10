import pymysql

try:
    print("🔌 Connecting to MySQL...")
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="",       # sửa nếu bạn có mật khẩu
        database="db_googlemap",
    )
    print("✅ Connection successful!")
    conn.close()
except pymysql.MySQLError as err:
    print("❌ Connection error:", err)

from dotenv import load_dotenv
import pymysql
import os

load_dotenv()

class SettingRepository:
    def __init__(self):
        host = "localhost"

        if os.getenv("IN_DOCKER") == "true":
            host = "host.docker.internal"

        try:
            print("Before connect")
            self.conn = pymysql.connect(
                host=host,
                user=os.getenv("DB_USER", "root"),
                password=os.getenv("DB_PASSWORD", ""),
                database=os.getenv("DB_NAME", "db_googlemap"),
                cursorclass=pymysql.cursors.DictCursor,
            )
            print("✅ Connected successfully to MySQL via XAMPP")
        except Exception as e:
            print(f"❌ MySQL connection error: {e}")

    def get_all(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT `key_name` AS `key`, `value` FROM settings")
        result = cursor.fetchall()
        cursor.close()
        return result

if __name__ == "__main__":
    repo = SettingRepository()
    print(repo.get_all())

from app.ai_config import settings
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from ggmap.model import collect_place_urls_from_keywords, process_places_from_urls
import json
import pymysql
import os
import platform
from datetime import datetime
from ggmap.content_cleaner import clean_urls_sync


def crawl_places(keywords: str):
    """Hàm crawl dữ liệu + clean website + lưu MySQL"""
    driver = None
    try:
        # ─────────────────────────────
        # 1. CONFIG SELENIUM
        # ─────────────────────────────
        chrome_options = webdriver.ChromeOptions()
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        if platform.system() == "Windows":
            driver_path = "chromedriver-win64/chromedriver.exe"
        elif platform.system() == "Linux":
            driver_path = "chromedriver-linux64/chromedriver"
        else:
            return {"message": "Hệ điều hành không được hỗ trợ!"}

        driver = webdriver.Chrome(
            service=Service(driver_path),
            options=chrome_options
        )

        keyword_name = keywords.replace(" ", "_")

        # ─────────────────────────────
        # 2. CRAWL GOOGLE MAPS
        # ─────────────────────────────
        collect_place_urls_from_keywords(driver, [keywords], keyword_name=keyword_name)
        process_places_from_urls(driver, keyword_name=keyword_name)

        driver.quit()
        driver = None

        # ─────────────────────────────
        # 3. ĐỌC JSON
        # ─────────────────────────────
        file_path = os.path.join("data", "data_result", f"{keyword_name}.json")

        if not os.path.exists(file_path):
            return {"message": "Không tìm thấy file JSON kết quả!"}

        with open(file_path, 'r', encoding='utf-8') as f:
            data_list = json.load(f)

        # ─────────────────────────────
        # 4. CLEAN WEBSITE (crawl4ai)
        # ─────────────────────────────
        print("Bắt đầu crawl website bằng crawl4ai...")

        urls = [item.get("website") for item in data_list if item.get("website")]
        urls = urls[:10]  # giới hạn để tránh chậm

        # ✅ try/except riêng — nếu crawl4ai lỗi thì vẫn tiếp tục lưu MySQL
        try:
            cleaned_data = clean_urls_sync(urls)
        except Exception as e:
            print(f"[crawl4ai] ❌ Lỗi toàn bộ: {e}")
            cleaned_data = [{"url": u, "title": None, "content": None} for u in urls]

        for item in data_list:
            for c in cleaned_data:
                if item.get("website") == c["url"]:
                    item["website_title"] = c["title"]
                    item["website_content"] = c["content"]

        print("Đã clean website xong.")

        # ─────────────────────────────
        # 5. LƯU MYSQL
        # ─────────────────────────────
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="db_googlemap",
            cursorclass=pymysql.cursors.DictCursor
        )

        p_name_final = keywords

        try:
            with conn.cursor() as cursor:
                for item in data_list:
                    p_name = item.get("title") or keywords
                    p_address = item.get("address") or "Không có địa chỉ"
                    p_name_final = p_name

                    data_llm_val = item.get("data_llm", {})
                    if isinstance(data_llm_val, str) and data_llm_val.strip():
                        try:
                            data_llm_val = json.loads(data_llm_val)
                        except:
                            pass

                    data_llm_str = json.dumps(data_llm_val, ensure_ascii=False)
                    current_date = datetime.now().strftime('%Y-%m-%d')

                    website = item.get("website")
                    website_title = item.get("website_title")
                    website_content = item.get("website_content")

                    sql = """
                    INSERT INTO locations 
                    (name, address, data_llm, scraped_date, website, website_title, website_content) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE 
                        address = VALUES(address), 
                        data_llm = VALUES(data_llm),
                        scraped_date = VALUES(scraped_date),
                        website = VALUES(website),
                        website_title = VALUES(website_title),
                        website_content = VALUES(website_content)
                    """

                    cursor.execute(sql, (
                        p_name,
                        p_address,
                        data_llm_str,
                        current_date,
                        website,
                        website_title,
                        website_content
                    ))

            conn.commit()

        finally:
            conn.close()

        return {"message": f"Crawl + AI clean thành công cho '{p_name_final}'"}

    except Exception as e:
        print(f"[crawl_places] ❌ Lỗi hệ thống: {e}")
        if driver:
            driver.quit()
        return {"error": f"Lỗi hệ thống: {str(e)}"}
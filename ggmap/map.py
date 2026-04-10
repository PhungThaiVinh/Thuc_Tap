from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from model import (
    process_places_from_urls,
    collect_place_urls_from_keywords
)

if __name__ == "__main__":
    driver = None
    try:
        input_keywords = input("Nhập từ khóa (cách nhau bằng dấu phẩy): ")
        keywords = [kw.strip() for kw in input_keywords.split(",") if kw.strip()]

        chrome_options = webdriver.ChromeOptions()

        # 🔥 QUAN TRỌNG
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        driver = webdriver.Chrome(
            service=Service(r"E:\Student\New folder\chromedriver-win64\chromedriver.exe"),
            options=chrome_options
        )

        for keyword in keywords:
            print(f"\n===== ĐANG XỬ LÝ: {keyword} =====")

            keyword_name = keyword.replace(" ", "_")

            # 🔹 Bước 1: lấy URL
            collect_place_urls_from_keywords(
                driver,
                [keyword],
                keyword_name=keyword_name
            )

            # 🔹 Bước 2: crawl chi tiết + crawl4ai
            process_places_from_urls(
                driver,
                keyword_name=keyword_name
            )

            # 🔥 chống block
            import time
            time.sleep(5)

    except Exception as e:
        print("Lỗi:", e)

    finally:
        if driver:
            driver.quit()
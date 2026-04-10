from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timedelta
import time, json, re, os, csv
import unicodedata
import uuid
from test_datallm import process_csv_file

# ✅ Dùng requests + BeautifulSoup thay crawl4ai (tránh lỗi asyncio trên Windows + FastAPI)
import requests
from bs4 import BeautifulSoup


# ─────────────────────────────────────────────
# WEBSITE CLEANER (sync, không cần asyncio)
# ─────────────────────────────────────────────

def _fetch_one(url: str) -> dict:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=10)
        resp.encoding = resp.apparent_encoding
        soup = BeautifulSoup(resp.text, "html.parser")

        title = soup.title.string.strip() if soup.title else None

        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        content = soup.get_text(separator="\n", strip=True)
        content = "\n".join(line for line in content.splitlines() if line.strip())
        content = content[:3000]

        print(f"[fetch] ✅ {url} | title={title}")
        return {"url": url, "title": title, "content": content}

    except Exception as e:
        print(f"[fetch] ❌ {url} => {e}")
        return {"url": url, "title": None, "content": None}


def clean_urls_sync(urls):
    if not urls:
        return []
    results = []
    for url in urls:
        results.append(_fetch_one(url))
    return results


# ─────────────────────────────────────────────
# UTILITIES
# ─────────────────────────────────────────────

def generate_unique_id():
    return str(uuid.uuid4())[:8]


def is_single_place_page(driver):
    try:
        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'DUwDvf'))
        )
        return True
    except:
        return False


# ─────────────────────────────────────────────
# SCROLL LIST
# ─────────────────────────────────────────────

def scroll_to_load_all(driver, max_items=20):
    try:
        scrollable_div = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="feed"]'))
        )

        previous = 0
        retry = 0

        while True:
            items = driver.find_elements(By.CSS_SELECTOR, 'div[role="feed"] > div > div[jsaction]')
            count = len(items)

            if count >= max_items:
                break

            if count == previous:
                retry += 1
                if retry >= 3:
                    break
            else:
                retry = 0
                previous = count

            driver.execute_script("arguments[0].scrollBy(0,1000);", scrollable_div)
            time.sleep(2)

    except Exception as e:
        print("Scroll lỗi:", e)


# ─────────────────────────────────────────────
# REVIEWS
# ─────────────────────────────────────────────

def open_reviews_tab(driver):
    try:
        tab = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, '//button[contains(@aria-label,"Reviews") or contains(@aria-label,"Đánh giá")]'))
        )
        driver.execute_script("arguments[0].click();", tab)
    except:
        pass


def scroll_reviews(driver, max_scrolls=8):
    try:
        box = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, '//div[contains(@class,"m6QErb")]'))
        )

        for _ in range(max_scrolls):
            driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", box)
            time.sleep(2)
    except:
        pass


def get_reviews(driver):
    reviews = []
    elements = driver.find_elements(By.CLASS_NAME, 'jftiEf')

    for e in elements:
        try:
            name = e.find_element(By.CLASS_NAME, 'd4r55').text
        except:
            name = "Ẩn danh"

        try:
            comment = e.find_element(By.CLASS_NAME, 'wiI7pd').text
        except:
            comment = ""

        try:
            star = e.find_element(By.CSS_SELECTOR, 'span[role="img"]').get_attribute('aria-label')
            star = float(re.search(r"\d+\.?\d*", star).group())
        except:
            star = None

        reviews.append({
            "name": name,
            "review": comment,
            "star": star
        })

    return reviews


# ─────────────────────────────────────────────
# SINGLE PLACE
# ─────────────────────────────────────────────

def process_single_place(driver):
    data = {}

    try:
        data["title"] = driver.find_element(By.CLASS_NAME, "DUwDvf").text
    except:
        data["title"] = ""

    try:
        data["address"] = driver.find_element(By.CLASS_NAME, "Io6YTe").text
    except:
        data["address"] = ""

    data["link"] = driver.current_url

    try:
        website_btn = driver.find_element(By.XPATH, '//a[contains(@aria-label,"Website")]')
        data["website"] = website_btn.get_attribute("href")
    except:
        data["website"] = None

    open_reviews_tab(driver)
    scroll_reviews(driver)

    data["reviews"] = get_reviews(driver)

    return data


# ─────────────────────────────────────────────
# COLLECT URL
# ─────────────────────────────────────────────

def collect_place_urls_from_keywords(driver, keywords, keyword_name="default"):
    urls = []

    for keyword in keywords:
        driver.get(f'https://www.google.com/maps/search/{keyword}/')
        time.sleep(5)

        scroll_to_load_all(driver)

        items = driver.find_elements(By.CSS_SELECTOR, 'a.hfpxzc')

        for i in items:
            link = i.get_attribute("href")
            if link:
                urls.append(link)

    os.makedirs("data/data_url", exist_ok=True)

    with open(f"data/data_url/{keyword_name}_urls.json", "w", encoding="utf-8") as f:
        json.dump(list(set(urls)), f, indent=2, ensure_ascii=False)


# ─────────────────────────────────────────────
# MAIN PROCESS
# ─────────────────────────────────────────────

def process_places_from_urls(driver, keyword_name="default"):
    url_path = f"data/data_url/{keyword_name}_urls.json"

    with open(url_path, "r", encoding="utf-8") as f:
        urls = json.load(f)

    all_data = []

    for url in urls:
        driver.get(url)
        time.sleep(4)

        data = process_single_place(driver)
        all_data.append(data)

    # ✅ clean website bằng requests (không dùng crawl4ai)
    print("Bắt đầu clean website...")

    websites = [d["website"] for d in all_data if d.get("website")]

    cleaned = clean_urls_sync(websites)

    for d in all_data:
        for c in cleaned:
            if d.get("website") == c["url"]:
                d["website_title"] = c["title"]
                d["website_content"] = c["content"]

    print("Đã clean xong.")

    os.makedirs("data/data_result", exist_ok=True)

    with open(f"data/data_result/{keyword_name}.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=2, ensure_ascii=False)

    print("DONE")
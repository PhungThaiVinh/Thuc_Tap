# ggmap/content_cleaner.py

import requests
from bs4 import BeautifulSoup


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


def clean_urls_sync(urls: list) -> list:
    print(f"[clean_urls_sync] Nhận {len(urls)} URLs")
    results = []
    for url in urls:
        results.append(_fetch_one(url))
    print(f"[clean_urls_sync] Hoàn tất {len(results)} URLs")
    return results
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque

SKIP_PATTERNS = [
    "login", "signup", "sign-up", "register", "cart", "checkout",
    "logout", "account", "password", "reset", "subscribe", "unsubscribe"
]

def should_skip(url):
    path = urlparse(url).path.lower()
    return any(pattern in path for pattern in SKIP_PATTERNS)

def crawl(base_url, max_pages=20, max_depth=3):
    domain = urlparse(base_url).netloc
    visited = set()
    queue = deque([(base_url, 0)])
    results = []

    headers = {"User-Agent": "Mozilla/5.0 (compatible; RAGBot/1.0)"}

    while queue and len(results) < max_pages:
        url, depth = queue.popleft()

        if url in visited or depth > max_depth:
            continue
        if should_skip(url):
            print(f"  [skip] {url}")
            continue

        visited.add(url)

        try:
            response = requests.get(url, headers=headers, timeout=10)
            if "text/html" not in response.headers.get("Content-Type", ""):
                continue

            soup = BeautifulSoup(response.text, "lxml")
            title = soup.title.string.strip() if soup.title and soup.title.string else url

            results.append({
                "url": url,
                "title": title,
                "html": response.text
            })
            print(f"  [crawled] ({len(results)}/{max_pages}) {url} — {title}")

            if depth < max_depth:
                for tag in soup.find_all("a", href=True):
                    abs_url = urljoin(url, tag["href"])
                    parsed = urlparse(abs_url)
                    # Stay on same domain, http/https only, strip fragments
                    if (parsed.netloc == domain
                            and parsed.scheme in ("http", "https")
                            and abs_url not in visited):
                        clean_url = parsed._replace(fragment="").geturl()
                        queue.append((clean_url, depth + 1))

        except Exception as e:
            print(f"  [error] {url} — {e}")

    return results


if __name__ == "__main__":
    import sys
    url = sys.argv[1] if len(sys.argv) > 1 else "https://books.toscrape.com"
    print(f"Crawling: {url}\n")
    pages = crawl(url, max_pages=20, max_depth=2)
    print(f"\nDone. Crawled {len(pages)} pages:")
    for p in pages:
        print(f"  {p['url']}")

from bs4 import BeautifulSoup
import re

REMOVE_TAGS = [
    "nav", "footer", "header", "aside", "script", "style", "noscript",
    "iframe", "form", "button", "input", "select", "textarea", "figure",
    "svg", "img", "video", "audio", "advertisement"
]

REMOVE_CLASS_KEYWORDS = [
    "nav", "navbar", "footer", "header", "sidebar", "cookie", "banner",
    "popup", "modal", "overlay", "ad", "advertisement", "breadcrumb",
    "menu", "social", "share", "related", "widget", "promo"
]

def _should_remove_by_class(tag):
    classes = " ".join(tag.get("class", [])).lower()
    tag_id = (tag.get("id") or "").lower()
    return any(kw in classes or kw in tag_id for kw in REMOVE_CLASS_KEYWORDS)

def extract(html, url="", title=""):
    soup = BeautifulSoup(html, "lxml")

    # Remove unwanted tags
    for tag in soup(REMOVE_TAGS):
        tag.decompose()

    # Remove elements matching noise class/id patterns
    for tag in soup.find_all(True):
        if tag.attrs is not None and _should_remove_by_class(tag):
            tag.decompose()

    # Get visible text
    raw_text = soup.get_text(separator="\n")

    # Clean up lines
    lines = []
    for line in raw_text.splitlines():
        line = line.strip()
        # Skip empty lines and very short noise lines
        if not line or len(line) < 3:
            continue
        # Skip lines that are purely punctuation / symbols
        if re.fullmatch(r"[^\w\s]+", line):
            continue
        lines.append(line)

    # Collapse consecutive duplicate lines
    deduped = []
    for line in lines:
        if not deduped or line != deduped[-1]:
            deduped.append(line)

    cleaned_text = "\n".join(deduped)

    return {
        "url": url,
        "title": title,
        "text": cleaned_text
    }


if __name__ == "__main__":
    from qa_support_bot.crawler.crawler import crawl

    print("Crawling a few pages for extraction test...\n")
    pages = crawl("https://books.toscrape.com", max_pages=3, max_depth=1)

    for page in pages:
        result = extract(page["html"], url=page["url"], title=page["title"])
        print(f"URL   : {result['url']}")
        print(f"Title : {result['title']}")
        print(f"Text  :\n{result['text'][:500]}")
        print("-" * 60)

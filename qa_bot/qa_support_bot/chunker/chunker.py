import uuid

def chunk_text(text, chunk_size=500, overlap=100):
    """Split text into overlapping chunks by word count."""
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))
        if end >= len(words):
            break
        start += chunk_size - overlap

    return chunks


def chunk_page(page, chunk_size=500, overlap=100):
    """
    Takes an extracted page dict { url, title, text }
    and returns a list of chunk dicts.
    """
    raw_chunks = chunk_text(page["text"], chunk_size, overlap)
    result = []

    for i, chunk in enumerate(raw_chunks):
        result.append({
            "chunk_id": str(uuid.uuid4()),
            "url": page["url"],
            "title": page["title"],
            "text": chunk,
            "chunk_index": i
        })

    return result


def chunk_pages(pages, chunk_size=500, overlap=100):
    """Chunk a list of extracted pages."""
    all_chunks = []
    for page in pages:
        chunks = chunk_page(page, chunk_size, overlap)
        all_chunks.extend(chunks)
    return all_chunks


if __name__ == "__main__":
    # import sys
    # sys.path.insert(0, ".")
    from qa_support_bot.crawler.crawler import crawl
    from qa_support_bot.extractor.extractor import extract

    print("Crawling...\n")
    pages = crawl("https://books.toscrape.com", max_pages=5, max_depth=1)

    print("\nExtracting...\n")
    extracted = [extract(p["html"], url=p["url"], title=p["title"]) for p in pages]

    print("Chunking...\n")
    all_chunks = chunk_pages(extracted, chunk_size=500, overlap=100)

    for page in extracted:
        page_chunks = [c for c in all_chunks if c["url"] == page["url"]]
        word_count = len(page["text"].split())
        print(f"URL    : {page['url']}")
        print(f"Words  : {word_count}")
        print(f"Chunks : {len(page_chunks)}")
        print(f"Sample : {page_chunks[0]['text'][:200] if page_chunks else 'N/A'}")
        print("-" * 60)

    print(f"\nTotal chunks across all pages: {len(all_chunks)}")

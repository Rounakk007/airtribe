# RAG Q&A Support Bot

A question-answering support bot built using **Retrieval Augmented Generation (RAG)**. It crawls a website, extracts and cleans the text, chunks and indexes it into a vector database, and answers user questions using only the crawled content — powered by Claude (Anthropic).

---

## Project Overview

### How it works

```
Website URL
    │
    ▼
[Crawler]         Fetches internal pages (same domain, depth-limited)
    │
    ▼
[Extractor]       Strips navbars, footers, scripts — keeps visible text
    │
    ▼
[Chunker]         Splits text into overlapping word-count chunks
    │
    ▼
[Embeddings]      Generates vectors using ONNX MiniLM-L6-v2 (local)
    │
    ▼
[Vector Store]    Stores chunks + embeddings in ChromaDB (persistent)
    │
    ▼
[Retrieval]       Embeds user query → cosine similarity search
    │
    ▼
[Claude]          Generates answer strictly from retrieved context
```

### Project Structure

```
airtribe/
├── qa_support_bot/
│   ├── crawler/crawler.py        # BFS web crawler
│   ├── extractor/extractor.py    # HTML text cleaner
│   ├── chunker/chunker.py        # Overlapping text chunker
│   ├── embeddings/embeddings.py  # Embedding function wrapper
│   ├── vectorstore/vectorstore.py # ChromaDB insert + search
│   ├── retrieval/retrieval.py    # RAG pipeline + Claude call
│   └── api/server.py             # FastAPI endpoints
├── main.py                       # Entry point
├── requirements.txt
└── .env.example
```

---

## Setup

### 1. Clone and install dependencies

```bash
git clone <repo-url>
cd airtribe
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
PORT=8080
COLLECTION_NAME=support_bot
```

### 3. Start the server

```bash
python main.py
```

Server runs at `http://localhost:8080`.

---

## Running the Crawler

### Via API (recommended)

Send a `POST /crawl` request with the target URL:

```bash
curl -X POST http://localhost:8080/crawl \
  -H "Content-Type: application/json" \
  -d '{
    "baseUrl": "https://example.com",
    "max_pages": 20,
    "max_depth": 2
  }'
```

**Parameters:**

| Field | Type | Default | Description |
|---|---|---|---|
| `baseUrl` | string | required | The website to crawl |
| `max_pages` | int | 20 | Maximum number of pages to crawl |
| `max_depth` | int | 2 | Maximum link depth from the base URL |

**Response:**

```json
{
  "message": "Crawling, extraction, chunking, and indexing complete.",
  "pages_crawled": 10,
  "chunks_indexed": 10,
  "urls": [
    "https://example.com/",
    "https://example.com/about"
  ]
}
```

### Via command line (standalone test)

```bash
python -m qa_support_bot.crawler.crawler https://example.com
```

---

## Testing the /ask Endpoint

Once the site has been crawled, ask questions against the indexed content.

### curl

```bash
curl -X POST http://localhost:8080/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this website about?"}'
```

### Postman

- Method: `POST`
- URL: `http://localhost:8080/ask`
- Body: `raw → JSON`

```json
{
  "question": "What categories of books are available?"
}
```

**Response:**

```json
{
  "answer": "Based on the available content, the following book categories are listed: Classics, Mystery, Travel, Historical Fiction, Romance, Philosophy, and Sequential Art.",
  "sources": [
    "https://books.toscrape.com/catalogue/category/books_1/index.html",
    "https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"
  ]
}
```

---

## Example Questions and Answers

These were tested against `https://books.toscrape.com`:

**Q: What categories of books are available?**
> Based on the context, the following categories are available: Classics, Mystery, Travel, Historical Fiction, Sequential Art, Philosophy, and Romance.

**Q: Are there any mystery books?**
> Yes. The Mystery category includes titles such as Sharp Objects (£47.82), A Murder in Time (£16.64), The Last Mile (£54.21), and more. All listed books are in stock.

**Q: What is this website about?**
> Books to Scrape is a demo website for web scraping practice. It displays books across various categories with randomly assigned prices and ratings that have no real meaning.

**Q: Do you sell electronics?**
> I don't have enough information to answer that based on the available content.

The last example shows the bot correctly refusing to answer questions outside the crawled content rather than hallucinating.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Server health check |
| POST | `/crawl` | Crawl a website and index content |
| POST | `/ask` | Ask a question against indexed content |

---

## Limitations

- **No incremental crawling** — re-crawling a URL appends duplicate chunks; the collection should be cleared first.
- **Static content only** — JavaScript-rendered pages (SPAs) are not supported since the crawler uses plain HTTP requests.
- **Chunk quality depends on page content** — pages with very little text produce a single small chunk with limited retrieval value.
- **Single collection** — all crawled sites share one ChromaDB collection; questions may pull results from previously crawled unrelated sites.
- **No authentication** — the API has no rate limiting or API key protection.

---

## Future Improvements

- **Incremental indexing** — detect and skip already-indexed URLs using URL hashing.
- **JavaScript rendering** — integrate Playwright or Selenium for SPA support.
- **Per-site collections** — isolate each crawled domain in its own ChromaDB collection.
- **Streaming responses** — stream Claude's answer token-by-token for faster perceived response.
- **Relevance threshold** — filter out low-similarity chunks before sending them to Claude.
- **API authentication** — add API key middleware for production use.
- **Scheduled re-crawling** — automatically re-index a site on a cron schedule to keep content fresh.

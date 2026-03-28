import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from qa_support_bot.crawler.crawler import crawl
from qa_support_bot.extractor.extractor import extract
from qa_support_bot.chunker.chunker import chunk_pages
from qa_support_bot.vectorstore.vectorstore import insert_chunks, clear_collection
from qa_support_bot.retrieval.retrieval import generate_answer

load_dotenv()

app = FastAPI(title="RAG Support Bot")


class CrawlRequest(BaseModel):
    baseUrl: HttpUrl
    max_pages: int = 20
    max_depth: int = 2


class AskRequest(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/crawl")
def crawl_endpoint(req: CrawlRequest):
    base_url = str(req.baseUrl)

    pages = crawl(base_url, max_pages=req.max_pages, max_depth=req.max_depth)
    if not pages:
        raise HTTPException(status_code=400, detail="No pages could be crawled from the given URL.")

    extracted = [extract(p["html"], url=p["url"], title=p["title"]) for p in pages]

    chunks = chunk_pages(extracted, chunk_size=500, overlap=100)

    insert_chunks(chunks)

    return {
        "message": "Crawling, extraction, chunking, and indexing complete.",
        "pages_crawled": len(pages),
        "chunks_indexed": len(chunks),
        "urls": [p["url"] for p in pages]
    }


@app.post("/recrawl")
def recrawl_endpoint(req: CrawlRequest):
    base_url = str(req.baseUrl)

    clear_collection()

    pages = crawl(base_url, max_pages=req.max_pages, max_depth=req.max_depth)
    if not pages:
        raise HTTPException(status_code=400, detail="No pages could be crawled from the given URL.")

    extracted = [extract(p["html"], url=p["url"], title=p["title"]) for p in pages]
    chunks = chunk_pages(extracted, chunk_size=500, overlap=100)
    insert_chunks(chunks)

    return {
        "message": "Collection cleared and re-indexed successfully.",
        "pages_crawled": len(pages),
        "chunks_indexed": len(chunks),
        "urls": [p["url"] for p in pages]
    }


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    result = generate_answer(req.question)

    return {
        "answer": result["answer"],
        "sources": result["sources"]
    }

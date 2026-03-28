import chromadb
import chromadb.utils.embedding_functions as ef

_embed_fn = ef.ONNXMiniLM_L6_V2()

_client = chromadb.PersistentClient(path="./chroma_db")


def get_collection(name: str = "support_bot"):
    return _client.get_or_create_collection(
        name=name,
        embedding_function=_embed_fn,
        metadata={"hnsw:space": "cosine"}
    )


def insert_chunks(chunks: list[dict], collection_name: str = "support_bot"):
    """Embed and insert chunks into ChromaDB."""
    collection = get_collection(collection_name)

    ids = [c["chunk_id"] for c in chunks]
    documents = [c["text"] for c in chunks]
    metadatas = [{"url": c["url"], "title": c["title"], "chunk_index": c["chunk_index"]} for c in chunks]

    # Insert in batches to avoid memory issues
    batch_size = 50
    for i in range(0, len(chunks), batch_size):
        collection.add(
            ids=ids[i:i + batch_size],
            documents=documents[i:i + batch_size],
            metadatas=metadatas[i:i + batch_size]
        )
        print(f"  Inserted batch {i // batch_size + 1} ({min(i + batch_size, len(chunks))}/{len(chunks)} chunks)")

    return collection


def clear_collection(collection_name: str = "support_bot"):
    """Delete and recreate the collection, wiping all stored embeddings."""
    try:
        _client.delete_collection(collection_name)
        print(f"  Collection '{collection_name}' cleared.")
    except Exception:
        pass
    return get_collection(collection_name)


def similarity_search(query: str, n_results: int = 5, collection_name: str = "support_bot"):
    """Return the top-n most relevant chunks for a query."""
    collection = get_collection(collection_name)
    results = collection.query(
        query_texts=[query],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )
    hits = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        hits.append({
            "text": doc,
            "url": meta["url"],
            "title": meta["title"],
            "score": round(1 - dist, 4)   # cosine similarity
        })
    return hits


if __name__ == "__main__":
    from qa_support_bot.crawler.crawler import crawl
    from qa_support_bot.extractor.extractor import extract
    from qa_support_bot.chunker.chunker import chunk_pages

    print("Crawling...\n")
    pages = crawl("https://books.toscrape.com", max_pages=10, max_depth=2)

    print("\nExtracting and chunking...\n")
    extracted = [extract(p["html"], url=p["url"], title=p["title"]) for p in pages]
    chunks = chunk_pages(extracted, chunk_size=500, overlap=100)
    print(f"Total chunks: {len(chunks)}\n")

    print("Inserting into ChromaDB...\n")
    insert_chunks(chunks)

    print("\nRunning test similarity searches...\n")
    queries = [
        "travel books",
        "mystery novels",
        "price of books"
    ]
    for q in queries:
        print(f"Query: '{q}'")
        hits = similarity_search(q, n_results=3)
        for h in hits:
            print(f"  [{h['score']}] {h['title']} — {h['url']}")
            print(f"  {h['text'][:120]}...")
        print()

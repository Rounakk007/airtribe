import chromadb.utils.embedding_functions as ef

# Uses ChromaDB's built-in ONNX MiniLM-L6-v2 model — no API key needed.
# Claude is used later at the retrieval/answer-generation step.
_embed_fn = ef.ONNXMiniLM_L6_V2()

def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Return a list of embedding vectors for the given texts."""
    return _embed_fn(texts)

import os
import anthropic
from dotenv import load_dotenv
from qa_support_bot.vectorstore.vectorstore import similarity_search

load_dotenv()

_client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a helpful support assistant.
Answer the user's question using ONLY the context provided below.
If the answer cannot be found in the context, say: "I don't have enough information to answer that based on the available content."
Do not make up information. Be concise and accurate."""


def retrieve(query: str, n_results: int = 5, collection_name: str = "support_bot") -> list[dict]:
    """Embed the query and fetch the top relevant chunks with metadata."""
    return similarity_search(query, n_results=n_results, collection_name=collection_name)


def generate_answer(query: str, n_results: int = 5, collection_name: str = "support_bot") -> dict:
    """
    Retrieve relevant chunks and generate an answer using Claude.
    Returns { answer, sources, chunks }
    """
    chunks = retrieve(query, n_results=n_results, collection_name=collection_name)

    if not chunks:
        return {
            "answer": "No relevant content found in the knowledge base.",
            "sources": [],
            "chunks": []
        }

    # Build context block
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i}] Title: {chunk['title']}\nURL: {chunk['url']}\n{chunk['text']}"
        )
    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""Context:
{context}

---

Question: {query}"""

    response = _client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    answer = response.content[0].text
    sources = list({c["url"] for c in chunks})   # deduplicated

    return {
        "answer": answer,
        "sources": sources,
        "chunks": chunks
    }


if __name__ == "__main__":
    test_questions = [
        "What categories of books are available?",
        "Are there any mystery books?",
        "What is this website about?",
        "Do you sell electronics?"
    ]

    for question in test_questions:
        print(f"Q: {question}")
        result = generate_answer(question)
        print(f"A: {result['answer']}")
        print(f"Sources: {result['sources']}")
        print("-" * 60)

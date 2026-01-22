from config import DOC_TOP_K, DOC_CHUNKS_FETCH_LIMIT
from embed_client import embed_text
from similarity import cosine_similarity
from ollama_client import chat_with_ollama
from doc_repo import fetch_user_chunks

def retrieve_top_chunks_across_user_docs(user_id: str, query: str, top_k: int = DOC_TOP_K) -> list[dict]:
    q_emb = embed_text(query)
    chunks = fetch_user_chunks(user_id=user_id, limit=DOC_CHUNKS_FETCH_LIMIT)

    scored = []
    for c in chunks:
        score = cosine_similarity(q_emb, c["embedding"])
        scored.append((score, c))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for s, c in scored[:top_k]]

def answer_from_user_pdfs(user_id: str, question: str) -> tuple[str, list[dict], str]:
    top = retrieve_top_chunks_across_user_docs(user_id, question)

    snippets = []
    for i, c in enumerate(top, start=1):
        snippets.append(f"[Snippet {i} | {c.get('filename','unknown.pdf')} | Page {c.get('page')}]\n{c.get('text','')}")

    context_block = "\n\n".join(snippets) if snippets else "No relevant text found."

    messages = [
        {"role": "system", "content": "Answer using ONLY the provided PDF snippets. If the answer is not present, say you cannot find it in the user documents."},
        {"role": "user", "content": f"Question:\n{question}\n\nPDF Snippets:\n{context_block}\n\nCite sources like (Snippet 2, filename, Page X)."}
    ]

    answer, api_used = chat_with_ollama(messages)
    return answer, top, api_used

import re
from config import DOC_MAX_CHUNK_TOKENS, DOC_CHUNK_OVERLAP

DEFAULT_MAX_CHARS_PER_CHUNK = 8000
MIN_CHUNK_CHARS = 30

def _clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\x00", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def _tokenize(text: str) -> list[str]:
    return re.findall(r"\S+", text)

def chunk_text(
    text: str,
    max_tokens: int = DOC_MAX_CHUNK_TOKENS,
    overlap: int = DOC_CHUNK_OVERLAP,
    max_chars: int = DEFAULT_MAX_CHARS_PER_CHUNK,
) -> list[str]:
    text = _clean_text(text)
    tokens = _tokenize(text)
    if not tokens:
        return []

    chunks: list[str] = []
    start = 0

    while start < len(tokens):
        end = min(start + max_tokens, len(tokens))
        chunk = " ".join(tokens[start:end]).strip()

        if chunk:
            if max_chars and len(chunk) > max_chars:
                chunk = chunk[:max_chars].strip()

            if len(chunk) >= MIN_CHUNK_CHARS:
                chunks.append(chunk)

        if end == len(tokens):
            break

        start = max(0, end - overlap)

    return chunks

def chunk_pages(pages: list[dict]) -> list[dict]:
    out: list[dict] = []
    for p in pages:
        page_text = _clean_text(p.get("text", ""))
        if not page_text:
            continue
        for c in chunk_text(page_text):
            out.append({"page": p["page"], "chunk_text": c})
    return out

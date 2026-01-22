import requests
from config import OLLAMA_BASE, EMBED_MODEL

def embed_text(text: str):
    """
    Robust embedding call:
    - If Ollama returns context-length error, shrink text and retry.
    """
    text = (text or "").replace("\x00", "").strip()
    if not text:
        return None

    def call(payload_text: str):
        payload = {"model": EMBED_MODEL, "prompt": payload_text}
        r = requests.post(f"{OLLAMA_BASE}/api/embeddings", json=payload, timeout=120)
        if not r.ok:
            raise RuntimeError(f"Ollama embeddings failed {r.status_code}: {r.text}")
        return r.json()["embedding"]

    # Try a few times, shrinking on context-length errors
    cur = text
    for _ in range(4):
        try:
            return call(cur)
        except RuntimeError as e:
            msg = str(e).lower()
            if "context length" in msg or "input length exceeds" in msg:
                # shrink aggressively and retry
                if len(cur) <= 200:
                    raise
                cur = cur[: max(200, len(cur) // 2)]
                continue
            raise

    # If all retries fail, raise the last error by calling once more
    return call(cur)

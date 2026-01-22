import requests
from config import OLLAMA_BASE, OLLAMA_CHAT_MODEL

def chat_with_ollama(messages: list[dict], timeout: int = 180) -> tuple[str, str]:
    url = f"{OLLAMA_BASE}/v1/chat/completions"
    payload = {"model": OLLAMA_CHAT_MODEL, "messages": messages}
    r = requests.post(url, json=payload, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    answer = (data["choices"][0]["message"]["content"] or "").strip()
    return answer, "ollama:/v1/chat/completions"


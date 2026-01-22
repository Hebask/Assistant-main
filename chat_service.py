from config import MAX_HISTORY_MESSAGES
from chat_repo import get_user_history, append_messages
from ollama_client import chat_with_ollama

def build_context_messages(user_id: str, user_message: str) -> tuple[list[dict], int]:
    history = get_user_history(user_id)

    trimmed = [
        {"role": m["role"], "content": m["content"]}
        for m in history
        if "role" in m and "content" in m
    ]

    trimmed = trimmed[-MAX_HISTORY_MESSAGES:]
    used_history = len(trimmed)

    trimmed.append({"role": "user", "content": user_message})
    return trimmed, used_history

def handle_chat(user_id: str, user_message: str) -> tuple[str, int, str]:
    context_messages, used_history = build_context_messages(user_id, user_message)

    answer, api_used = chat_with_ollama(context_messages)

    append_messages(user_id, [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": answer},
    ])

    return answer, used_history, api_used

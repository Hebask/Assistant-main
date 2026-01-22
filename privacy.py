import re

STRONG_PERSONAL_PHRASES = [
    "about me", "what do you know about me", "who am i",
    "my name", "where do i live", "i live", "remember",
    "our chat", "my profile", "my info", "my information"
]

def is_personal_query(text: str) -> bool:
    t = text.strip().lower()

    if any(p in t for p in STRONG_PERSONAL_PHRASES):
        return True

    # conservative: short self-referential
    if len(t.split()) <= 10 and re.search(r"\b(my|me|i)\b", t):
        return True

    return False

from datetime import datetime, timezone
from db import get_chat_collection

def _utc_now():
    return datetime.now(timezone.utc).isoformat()

def get_user_history(user_id: str) -> list[dict]:
    col = get_chat_collection()
    doc = col.find_one({"user_id": user_id}, {"_id": 0, "messages": 1})
    return doc["messages"] if doc and "messages" in doc else []

def append_messages(user_id: str, new_messages: list[dict]) -> None:
    col = get_chat_collection()
    stamped = [{**m, "ts": _utc_now()} for m in new_messages]

    col.update_one(
        {"user_id": user_id},
        {
            "$setOnInsert": {"user_id": user_id, "created_at": _utc_now()},
            "$push": {"messages": {"$each": stamped}},
            "$set": {"updated_at": _utc_now()},
        },
        upsert=True
    )

def clear_history(user_id: str) -> None:
    col = get_chat_collection()
    col.update_one(
        {"user_id": user_id},
        {"$set": {"messages": [], "updated_at": _utc_now()}},
        upsert=True
    )


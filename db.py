from pymongo import MongoClient, ASCENDING
from config import (
    MONGODB_URI, DB_NAME,
    CHAT_COLLECTION,
    DOC_COLLECTION, DOC_CHUNKS_COLLECTION
)

_client = None

def get_db():
    global _client
    if _client is None:
        _client = MongoClient(MONGODB_URI)
    return _client[DB_NAME]

def get_chat_collection():
    col = get_db()[CHAT_COLLECTION]
    col.create_index([("user_id", ASCENDING)], unique=True)
    return col

def get_documents_collection():
    col = get_db()[DOC_COLLECTION]
    col.create_index([("user_id", ASCENDING), ("created_at", ASCENDING)])
    return col

def get_doc_chunks_collection():
    col = get_db()[DOC_CHUNKS_COLLECTION]
    col.create_index([("user_id", ASCENDING), ("doc_id", ASCENDING)])
    col.create_index([("doc_id", ASCENDING), ("chunk_index", ASCENDING)])
    return col

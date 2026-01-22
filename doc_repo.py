from datetime import datetime, timezone
from bson import ObjectId
from db import get_documents_collection, get_doc_chunks_collection

def _utc_now():
    return datetime.now(timezone.utc).isoformat()

def create_document(user_id: str, filename: str) -> str:
    col = get_documents_collection()
    res = col.insert_one({
        "user_id": user_id,
        "filename": filename,
        "status": "processing",
        "created_at": _utc_now(),
        "updated_at": _utc_now(),
    })
    return str(res.inserted_id)

def mark_document_ready(doc_id: str, total_pages: int, total_chunks: int):
    col = get_documents_collection()
    col.update_one(
        {"_id": ObjectId(doc_id)},
        {"$set": {
            "status": "ready",
            "total_pages": total_pages,
            "total_chunks": total_chunks,
            "updated_at": _utc_now(),
        }}
    )

def get_document(doc_id: str) -> dict | None:
    col = get_documents_collection()
    d = col.find_one({"_id": ObjectId(doc_id)}, {"_id": 0})
    return d

def insert_chunks(user_id: str, doc_id: str, filename: str, chunks: list[dict]):
    col = get_doc_chunks_collection()
    if not chunks:
        return
    docs = []
    for c in chunks:
        docs.append({
            "user_id": user_id,
            "doc_id": doc_id,
            "filename": filename,
            "chunk_index": c["chunk_index"],
            "page": c["page"],
            "text": c["text"],
            "embedding": c["embedding"],
            "created_at": _utc_now(),
        })
    col.insert_many(docs)

def fetch_user_chunks(user_id: str, limit: int) -> list[dict]:
    col = get_doc_chunks_collection()
    return list(col.find({"user_id": user_id}, {"_id": 0}).limit(limit))

from fastapi import FastAPI, HTTPException, UploadFile, File
from schemas import (
    ChatRequest, ChatResponse,
    HistoryResponse, Message,
    UploadDocsResponse, UploadDocItem,
    AskUserDocsRequest, AskUserDocsResponse
)

from chat_service import handle_chat
from chat_repo import get_user_history, clear_history

from pdf_loader import extract_pdf_text
from chunker import chunk_pages
from embed_client import embed_text
from doc_repo import create_document, insert_chunks, mark_document_ready
from rag_service import answer_from_user_pdfs

import time
import re

app = FastAPI(title="Assistant API (Chat + Mongo + PDF RAG)")
EMBED_MAX_TOKENS = 80
EMBED_MAX_CHARS = 1200
EMBED_THROTTLE_SEC = 0.03  # avoid overwhelming Ollama during bulk uploads


def clamp_for_embedding(text: str) -> str:
    """
    Make text safer for embedding:
    - remove null bytes
    - trim whitespace
    - hard-cap whitespace token count
    - hard-cap char length
    """
    text = (text or "").replace("\x00", "").strip()
    if not text:
        return ""

    tokens = re.findall(r"\S+", text)
    if len(tokens) > EMBED_MAX_TOKENS:
        text = " ".join(tokens[:EMBED_MAX_TOKENS])

    if len(text) > EMBED_MAX_CHARS:
        text = text[:EMBED_MAX_CHARS]

    return text


@app.get("/health")
def health():
    return {"status": "ok"}


# ---------------- Chat ----------------
@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    answer, used_history, api_used = handle_chat(req.user_id, req.message)
    return ChatResponse(
        user_id=req.user_id,
        answer=answer,
        used_history_messages=used_history,
        api_used=api_used
    )


@app.get("/history/{user_id}", response_model=HistoryResponse)
def history(user_id: str):
    msgs = get_user_history(user_id)
    clean = [Message(role=m["role"], content=m["content"]) for m in msgs if "role" in m and "content" in m]
    return HistoryResponse(user_id=user_id, messages=clean)


@app.delete("/history/{user_id}")
def delete_history(user_id: str):
    clear_history(user_id)
    return {"status": "cleared", "user_id": user_id}


# ---------------- Documents: Upload single ----------------
@app.post("/documents/upload", response_model=UploadDocsResponse)
async def upload_document(user_id: str, file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    pdf_bytes = await file.read()
    doc_id = create_document(user_id=user_id, filename=file.filename)

    pages = extract_pdf_text(pdf_bytes)
    chunks_raw = chunk_pages(pages)

    chunks_to_store = []
    stored_idx = 0

    for ch in chunks_raw:
        raw = ch.get("chunk_text") or ""
        txt = clamp_for_embedding(raw)
        if not txt:
            continue

        try:
            emb = embed_text(txt)
        except RuntimeError as e:
            continue

        time.sleep(EMBED_THROTTLE_SEC)

        chunks_to_store.append({
            "chunk_index": stored_idx,
            "page": ch["page"],
            "text": txt,
            "embedding": emb
        })
        stored_idx += 1

    insert_chunks(user_id=user_id, doc_id=doc_id, filename=file.filename, chunks=chunks_to_store)
    mark_document_ready(doc_id, total_pages=len(pages), total_chunks=len(chunks_to_store))

    return UploadDocsResponse(uploaded=[
        UploadDocItem(
            filename=file.filename,
            doc_id=doc_id,
            status="ready",
            pages=len(pages),
            chunks=len(chunks_to_store)
        )
    ])


# ---------------- Documents: Upload multiple (up to 10) ----------------
@app.post("/documents/upload-multiple", response_model=UploadDocsResponse)
async def upload_multiple_documents(user_id: str, files: list[UploadFile] = File(...)):
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 PDFs allowed per upload.")

    uploaded = []

    for f in files:
        if not f.filename.lower().endswith(".pdf"):
            continue

        pdf_bytes = await f.read()
        doc_id = create_document(user_id=user_id, filename=f.filename)

        pages = extract_pdf_text(pdf_bytes)
        chunks_raw = chunk_pages(pages)

        chunks_to_store = []
        stored_idx = 0

        for ch in chunks_raw:
            raw = ch.get("chunk_text") or ""
            txt = clamp_for_embedding(raw)
            if not txt:
                continue

            try:
                emb = embed_text(txt)
            except RuntimeError as e:
                continue

            time.sleep(EMBED_THROTTLE_SEC)

            chunks_to_store.append({
                "chunk_index": stored_idx,
                "page": ch["page"],
                "text": txt,
                "embedding": emb
            })
            stored_idx += 1

        insert_chunks(user_id=user_id, doc_id=doc_id, filename=f.filename, chunks=chunks_to_store)
        mark_document_ready(doc_id, total_pages=len(pages), total_chunks=len(chunks_to_store))

        uploaded.append(UploadDocItem(
            filename=f.filename,
            doc_id=doc_id,
            status="ready",
            pages=len(pages),
            chunks=len(chunks_to_store)
        ))

    return UploadDocsResponse(uploaded=uploaded)


# ---------------- Documents: Ask across ALL user PDFs ----------------
@app.post("/documents/ask", response_model=AskUserDocsResponse)
def ask_across_user_documents(req: AskUserDocsRequest):
    answer, chunks, api_used = answer_from_user_pdfs(req.user_id, req.question)

    citations = [
        {
            "filename": c.get("filename"),
            "doc_id": c.get("doc_id"),
            "page": c.get("page"),
            "chunk_index": c.get("chunk_index"),
        }
        for c in chunks
    ]

    return AskUserDocsResponse(
        answer=answer,
        citations=citations,
        api_used=api_used
    )
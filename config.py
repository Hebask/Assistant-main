import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017")
DB_NAME = os.getenv("DB_NAME", "assistant_db")

CHAT_COLLECTION = os.getenv("CHAT_COLLECTION", "user_chats")

DOC_COLLECTION = os.getenv("DOC_COLLECTION", "documents")
DOC_CHUNKS_COLLECTION = os.getenv("DOC_CHUNKS_COLLECTION", "document_chunks")

OLLAMA_BASE = os.getenv("OLLAMA_BASE", "http://127.0.0.1:11434")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "deepseek-r1:latest")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text:latest")

MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))

DOC_MAX_CHUNK_TOKENS = 350
DOC_CHUNK_OVERLAP = 60
DOC_TOP_K = int(os.getenv("DOC_TOP_K", "6"))
DOC_CHUNKS_FETCH_LIMIT = int(os.getenv("DOC_CHUNKS_FETCH_LIMIT", "2000"))

MAX_UPLOAD_FILES = int(os.getenv("MAX_UPLOAD_FILES", "10"))

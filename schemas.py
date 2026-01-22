from pydantic import BaseModel, Field
from typing import List, Literal

Role = Literal["user", "assistant"]

class ChatRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)

class ChatResponse(BaseModel):
    user_id: str
    answer: str
    used_history_messages: int
    api_used: str

class Message(BaseModel):
    role: Role
    content: str

class HistoryResponse(BaseModel):
    user_id: str
    messages: List[Message]

# Documents
class UploadDocItem(BaseModel):
    filename: str
    doc_id: str
    status: str
    pages: int
    chunks: int

class UploadDocsResponse(BaseModel):
    uploaded: List[UploadDocItem]

class AskUserDocsRequest(BaseModel):
    user_id: str
    question: str

class AskUserDocsResponse(BaseModel):
    answer: str
    citations: List[dict]
    api_used: str

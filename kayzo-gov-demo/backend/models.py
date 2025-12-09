from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class User(BaseModel):
    id: str
    username: str
    password_hash: str
    role: str  # "admin", "analyst", "viewer"


class Document(BaseModel):
    id: str
    filename: str
    text_content: str
    uploaded_by: str
    uploaded_at: datetime


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class QuestionRequest(BaseModel):
    document_id: str
    question: str


class AnswerResponse(BaseModel):
    answer: str


class DocumentResponse(BaseModel):
    id: str
    filename: str
    text_content: str
    uploaded_by: str
    uploaded_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


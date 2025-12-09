from fastapi import FastAPI, UploadFile, File, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List
import os
import re

from models import (
    LoginRequest, TokenResponse, QuestionRequest, AnswerResponse,
    DocumentResponse, DocumentListResponse
)
from auth import login as auth_login
from rbac import get_current_user, require_role
from storage import (
    save_document, get_document, get_user_documents, get_all_documents
)
from pdf_extract import extract_text_from_pdf
from excel_extract import extract_text_from_excel
from ocr import perform_ocr
from ai import answer_question
from models import User

app = FastAPI(title="KayzoGov Document Intelligence API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and other security issues"""
    # Remove path components
    filename = os.path.basename(filename)
    # Remove any non-alphanumeric characters except dots, dashes, and underscores
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return filename


def validate_file_type(filename: str) -> bool:
    """Validate that file is .pdf, .txt, .xlsx, or .xls"""
    allowed_extensions = {'.pdf', '.txt', '.xlsx', '.xls'}
    ext = os.path.splitext(filename.lower())[1]
    return ext in allowed_extensions


@app.post("/login", response_model=TokenResponse)
async def login_endpoint(login_request: LoginRequest):
    """Login endpoint"""
    return await auth_login(login_request)


@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(["admin", "analyst"]))
):
    """Upload a document (Admin and Analyst only)"""
    
    # Validate file type
    if not validate_file_type(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .pdf, .txt, .xlsx, and .xls files are allowed"
        )
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.filename)
    
    # Read file content
    try:
        file_content = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error reading file: {str(e)}"
        )
    
    # Extract text based on file type
    text_content = None
    ext = os.path.splitext(safe_filename.lower())[1]
    
    if ext == '.txt':
        # Read text file directly
        try:
            text_content = file_content.decode('utf-8')
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Text file must be UTF-8 encoded"
            )
    elif ext == '.pdf':
        # Try to extract text from PDF
        text_content = extract_text_from_pdf(file_content)
        
        # If no text extracted, it's likely a scanned PDF - use OCR
        if not text_content or len(text_content.strip()) < 50:
            try:
                text_content = perform_ocr(file_content, is_pdf=True)
                if not text_content:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Could not extract text from PDF. OCR processing failed."
                    )
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"OCR processing failed: {str(e)}"
                )
    elif ext in {'.xlsx', '.xls'}:
        # Extract text from Excel file
        try:
            text_content = extract_text_from_excel(file_content)
            if not text_content:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Could not extract text from Excel file. File may be empty or corrupted."
                )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error processing Excel file: {str(e)}"
            )
    
    if not text_content or len(text_content.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not extract any text from the document"
        )
    
    # Save document
    try:
        doc_id = save_document(
            filename=safe_filename,
            text_content=text_content,
            uploaded_by=current_user.username
        )
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"document_id": doc_id, "filename": safe_filename}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error saving document: {str(e)}"
        )


@app.get("/documents", response_model=DocumentListResponse)
async def list_documents(current_user: User = Depends(get_current_user)):
    """List all documents accessible to the user"""
    if current_user.role == "admin":
        documents = get_all_documents()
    else:
        documents = get_user_documents(current_user.username)
    
    document_responses = [
        DocumentResponse(
            id=doc.id,
            filename=doc.filename,
            text_content=doc.text_content,
            uploaded_by=doc.uploaded_by,
            uploaded_at=doc.uploaded_at
        )
        for doc in documents
    ]
    
    return DocumentListResponse(documents=document_responses)


@app.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document_detail(
    document_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get document details by ID"""
    document = get_document(document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check access: admin can see all, others can only see their own
    if current_user.role != "admin" and document.uploaded_by != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        text_content=document.text_content,
        uploaded_by=document.uploaded_by,
        uploaded_at=document.uploaded_at
    )


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(
    question_request: QuestionRequest,
    current_user: User = Depends(get_current_user)
):
    """Ask a question about a document"""
    # Get the document
    document = get_document(question_request.document_id)
    
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Check access: admin can access all, others can only access their own
    if current_user.role != "admin" and document.uploaded_by != current_user.username:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Get answer from AI
    try:
        answer = answer_question(document.text_content, question_request.question)
        return AnswerResponse(answer=answer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing question: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "KayzoGov Document Intelligence API"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


from datetime import datetime
from passlib.context import CryptContext
from typing import Optional, Dict, List
from models import User, Document
import uuid

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory storage
users_db: Dict[str, User] = {}
documents_db: Dict[str, Document] = {}

# Initialize demo users
def _init_demo_users():
    """Initialize hardcoded demo users"""
    demo_users = [
        {
            "id": str(uuid.uuid4()),
            "username": "admin",
            "password": "admin123",
            "role": "admin"
        },
        {
            "id": str(uuid.uuid4()),
            "username": "analyst",
            "password": "analyst123",
            "role": "analyst"
        },
        {
            "id": str(uuid.uuid4()),
            "username": "viewer",
            "password": "viewer123",
            "role": "viewer"
        }
    ]
    
    for user_data in demo_users:
        user = User(
            id=user_data["id"],
            username=user_data["username"],
            password_hash=pwd_context.hash(user_data["password"]),
            role=user_data["role"]
        )
        users_db[user_data["username"]] = user

# Initialize on import
_init_demo_users()


def get_user_by_username(username: str) -> Optional[User]:
    """Get user by username"""
    return users_db.get(username)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return pwd_context.verify(plain_password, hashed_password)


def save_document(filename: str, text_content: str, uploaded_by: str) -> str:
    """Save a document and return its ID"""
    doc_id = str(uuid.uuid4())
    document = Document(
        id=doc_id,
        filename=filename,
        text_content=text_content,
        uploaded_by=uploaded_by,
        uploaded_at=datetime.now()
    )
    documents_db[doc_id] = document
    return doc_id


def get_document(doc_id: str) -> Optional[Document]:
    """Get a document by ID"""
    return documents_db.get(doc_id)


def get_user_documents(username: str) -> List[Document]:
    """Get all documents uploaded by a user"""
    return [doc for doc in documents_db.values() if doc.uploaded_by == username]


def get_all_documents() -> List[Document]:
    """Get all documents (for admin)"""
    return list(documents_db.values())


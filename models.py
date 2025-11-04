from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from bson import ObjectId

class User(BaseModel):
    name: str
    email: str
    password_hash: str
    created_at: datetime = datetime.utcnow()

class Message(BaseModel):
    role: str  # "user" or "assistant"
    text: str
    timestamp: datetime = datetime.utcnow()

class ExtractedEntities(BaseModel):
    experience: List[Dict[str, Any]] = []
    skills: List[str] = []
    education: List[Dict[str, Any]] = []
    contact: Dict[str, str] = {}

class Session(BaseModel):
    user_id: Optional[str] = None
    session_id: str
    messages: List[Message] = []
    extracted_entities: ExtractedEntities = ExtractedEntities()
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

class ResumeData(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    experience: List[Dict[str, Any]] = []
    education: List[Dict[str, Any]] = []
    skills: List[str] = []

class Resume(BaseModel):
    user_id: str
    session_id: str
    summary: Optional[str] = None
    experience: List[Dict[str, Any]] = []
    skills: List[str] = []
    education: List[Dict[str, Any]] = []
    pdf_path: Optional[str] = None
    docx_path: Optional[str] = None
    created_at: datetime = datetime.utcnow()

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None
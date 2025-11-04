from fastapi import APIRouter, HTTPException, Depends
from database import users_collection, serialize_doc
from services.auth_service import AuthService
from models import User
import bcrypt
from datetime import datetime
import os

router = APIRouter()
auth_service = AuthService(os.getenv("SECRET_KEY", "your-secret-key"))

@router.post("/register")
async def register_user(name: str, email: str, password: str):
    # Check if user exists
    existing_user = await users_collection.find_one({"email": email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # Create user
    user_data = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "created_at": datetime.utcnow()
    }
    
    result = await users_collection.insert_one(user_data)
    user_data["_id"] = str(result.inserted_id)
    
    # Generate token
    token = auth_service.create_access_token(str(result.inserted_id))
    
    return {
        "user": serialize_doc(user_data),
        "access_token": token,
        "token_type": "bearer"
    }

@router.post("/login")
async def login_user(email: str, password: str):
    # Find user
    user = await users_collection.find_one({"email": email})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not bcrypt.checkpw(password.encode('utf-8'), user["password_hash"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token
    token = auth_service.create_access_token(str(user["_id"]))
    
    return {
        "user": serialize_doc(user),
        "access_token": token,
        "token_type": "bearer"
    }

@router.get("/profile")
async def get_profile(user_id: str = Depends(auth_service.get_current_user)):
    user = await users_collection.find_one({"_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return serialize_doc(user)
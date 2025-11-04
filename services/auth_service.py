from datetime import datetime, timedelta
import jwt
import bcrypt
from typing import Optional, Dict
from database import users_collection
from bson import ObjectId
from fastapi import HTTPException

class AuthService:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
    
    async def create_user(self, email: str, password: str) -> Dict:
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user = {
            "email": email,
            "password": hashed_password,
            "created_at": datetime.utcnow(),
            "is_active": True
        }
        
        result = await users_collection.insert_one(user)
        user["_id"] = str(result.inserted_id)
        return user
    
    async def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        user = await users_collection.find_one({"email": email})
        if not user:
            return None
        
        if bcrypt.checkpw(password.encode('utf-8'), user["password"]):
            return user
        return None
    
    def create_access_token(self, user_id: str) -> str:
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(hours=24)
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> Optional[str]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload.get("user_id")
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    async def get_current_user(self, token: str) -> str:
        user_id = self.verify_token(token)
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return user_id
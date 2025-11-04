from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb+srv://mukherjeetrina006_db_user:trina1234@cluster0.3q0u6lk.mongodb.net/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "resumate_db")

client = AsyncIOMotorClient(MONGODB_URL)
database = client[DATABASE_NAME]

# Collections
users_collection = database.users
sessions_collection = database.sessions
resumes_collection = database.resumes

# Helper function to serialize ObjectId
def serialize_doc(doc):
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc
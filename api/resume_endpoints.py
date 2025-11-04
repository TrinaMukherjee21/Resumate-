from fastapi import APIRouter, HTTPException
from database import resumes_collection, sessions_collection, serialize_doc
from models import Resume, ResumeData
from datetime import datetime

router = APIRouter()

@router.post("/save-resume/{session_id}")
async def save_resume(session_id: str, user_id: str = None):
    # Get session data
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")
    
    # Create resume document
    resume_data = session["extracted_data"]
    resume_doc = {
        "user_id": user_id or "anonymous",
        "session_id": session_id,
        "summary": resume_data.get("summary"),
        "experience": resume_data.get("experience", []),
        "skills": resume_data.get("skills", []),
        "education": resume_data.get("education", []),
        "contact": {
            "name": resume_data.get("name"),
            "email": resume_data.get("email"),
            "phone": resume_data.get("phone"),
            "location": resume_data.get("location")
        },
        "pdf_path": None,
        "docx_path": None,
        "created_at": datetime.utcnow()
    }
    
    # Save to resumes collection
    result = await resumes_collection.insert_one(resume_doc)
    resume_doc["_id"] = str(result.inserted_id)
    
    return serialize_doc(resume_doc)

@router.get("/user-resumes/{user_id}")
async def get_user_resumes(user_id: str):
    resumes = []
    async for resume in resumes_collection.find({"user_id": user_id}):
        resumes.append(serialize_doc(resume))
    
    return {"resumes": resumes}

@router.get("/resume/{resume_id}")
async def get_resume(resume_id: str):
    from bson import ObjectId
    
    try:
        resume = await resumes_collection.find_one({"_id": ObjectId(resume_id)})
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return serialize_doc(resume)
    except:
        raise HTTPException(status_code=400, detail="Invalid resume ID")

@router.delete("/resume/{resume_id}")
async def delete_resume(resume_id: str):
    from bson import ObjectId
    
    try:
        result = await resumes_collection.delete_one({"_id": ObjectId(resume_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return {"status": "deleted"}
    except:
        raise HTTPException(status_code=400, detail="Invalid resume ID")
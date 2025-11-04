from fastapi import APIRouter, HTTPException, Depends, Request
from database import sessions_collection, serialize_doc
from models import ChatMessage, ResumeData, Message, ExtractedEntities
from services.llm_service import OpenAIService
from services.ner_service import NERService
import uuid
from datetime import datetime

router = APIRouter()
llm_service = None
ner_service = NERService()

def get_llm_service():
    global llm_service
    if not llm_service:
        import os
        llm_service = OpenAIService(os.getenv("OPENAI_API_KEY"))
    return llm_service

@router.post("/session/start")
async def start_session():
    session_id = str(uuid.uuid4())
    session = {
        "session_id": session_id,
        "user_id": None,
        "messages": [],
        "extracted_entities": {
            "experience": [],
            "skills": [],
            "education": [],
            "contact": {}
        },
        "assistant_data": {},
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    await sessions_collection.insert_one(session)
    return {"session_id": session_id}

@router.post("/session/{session_id}/message")
async def send_message(session_id: str, request: Request, llm: OpenAIService = Depends(get_llm_service)):
    body = await request.json()
    role = body.get("role", "user")
    text = body.get("text", "")
    
    # Get session
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Initialize assistant session data if not exists
    if "assistant_data" not in session:
        session["assistant_data"] = {}
    
    # Update conversation
    user_msg = Message(role=role, text=text)
    session["messages"].append(user_msg.dict())
    
    # Load existing session data into LLM service
    if "assistant_data" in session:
        llm.load_session_data(session["assistant_data"])
    
    # Generate intelligent response using resume assistant
    messages = [{"role": "user", "content": text}]
    response = llm.chat_completion(messages, temperature=0.7)
    
    # Store assistant's session data back to database
    session["assistant_data"] = llm.get_session_data()
    
    # Extract collected data for resume building
    session_data = llm.get_session_data()
    collected_data = session_data.get('collected_data', {})
    if collected_data:
        # Update contact info
        session["extracted_entities"]["contact"].update({
            "name": collected_data.get("name"),
            "email": collected_data.get("email"),
            "phone": collected_data.get("phone"),
            "location": collected_data.get("location")
        })
        
        # Update education
        if any(key in collected_data for key in ["degree", "university", "graduation_year", "gpa"]):
            session["extracted_entities"]["education"] = [{
                "degree": collected_data.get("degree"),
                "university": collected_data.get("university"),
                "graduation_year": collected_data.get("graduation_year"),
                "gpa": collected_data.get("gpa")
            }]
        
        # Update experience
        if "experience" in collected_data and collected_data["experience"]:
            session["extracted_entities"]["experience"] = collected_data["experience"]
        
        # Update projects
        if "projects" in collected_data and collected_data["projects"]:
            session["extracted_entities"]["projects"] = collected_data["projects"]
        
        # Update skills
        all_skills = []
        if "programming_languages" in collected_data:
            all_skills.extend(collected_data["programming_languages"])
        if "frameworks" in collected_data:
            all_skills.extend(collected_data["frameworks"])
        if "tools" in collected_data:
            all_skills.extend(collected_data["tools"])
        if all_skills:
            session["extracted_entities"]["skills"] = all_skills
    
    bot_msg = Message(role="assistant", text=response)
    session["messages"].append(bot_msg.dict())
    
    await sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {
            "messages": session["messages"],
            "extracted_entities": session["extracted_entities"],
            "assistant_data": session.get("assistant_data", {}),
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {"assistant_text": response}

@router.get("/session/{session_id}/resume")
async def get_session_resume(session_id: str):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Extract structured resume from conversation
    if session.get("extracted_data"):
        return session["extracted_data"]
    
    # If no extracted data, return entities
    entities = session.get("extracted_entities", {})
    return {
        "name": entities.get("contact", {}).get("name"),
        "email": entities.get("contact", {}).get("email"),
        "phone": entities.get("contact", {}).get("phone"),
        "experience": entities.get("experience", []),
        "skills": entities.get("skills", []),
        "education": entities.get("education", [])
    }

@router.post("/chat")
async def chat_legacy(message: ChatMessage, llm: OpenAIService = Depends(get_llm_service)):
    # Legacy endpoint for backward compatibility
    session_id = message.session_id
    if not session_id:
        # Start new session
        start_response = await start_session()
        session_id = start_response["session_id"]
    
    # Send message
    request_data = {"role": "user", "text": message.message}
    response = await send_message(session_id, request_data, llm)
    return {"response": response["assistant_text"], "session_id": session_id}

@router.post("/extract/{session_id}")
async def extract_resume(session_id: str, llm: OpenAIService = Depends(get_llm_service)):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Combine conversation and NER entities
    full_text = " ".join([msg.get("text", "") for msg in session.get("messages", [])])
    
    # Use LLM to structure the data
    messages = [
        {"role": "system", "content": "Extract resume data as JSON with fields: name, email, phone, location, experience, education, skills"},
        {"role": "user", "content": f"Conversation: {full_text}\nNER Entities: {session.get('extracted_entities', {})}"}
    ]
    
    structured_response = llm.chat_completion(messages, temperature=0.1)
    
    try:
        import json
        resume_dict = json.loads(structured_response)
        resume_data = ResumeData(**resume_dict)
    except:
        # Fallback to basic extraction
        resume_data = ResumeData()
        entities = session.get("extracted_entities", {})
        resume_data.name = entities.get("name")
        resume_data.email = entities.get("email")
        resume_data.phone = entities.get("phone")
        resume_data.location = entities.get("location")
    
    await sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {"extracted_data": resume_data.dict()}}
    )
    
    return resume_data

@router.get("/session/{session_id}")
async def get_session(session_id: str):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session["session_id"],
        "messages": session.get("messages", []),
        "extracted_entities": session.get("extracted_entities", {}),
        "extracted_data": session.get("extracted_data")
    }
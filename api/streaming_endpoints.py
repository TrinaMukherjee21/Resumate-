from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from database import sessions_collection
from services.llm_service import OpenAIService
from services.ner_service import NERService
import json
import asyncio
import os

router = APIRouter()
ner_service = NERService()

def get_llm_service():
    return OpenAIService(os.getenv("OPENAI_API_KEY"))

@router.get("/stream/{session_id}")
async def stream_response(session_id: str, message: str):
    """Server-Sent Events endpoint for streaming responses"""
    
    async def generate_stream():
        try:
            # Get session
            session = await sessions_collection.find_one({"session_id": session_id})
            if not session:
                yield f"data: {json.dumps({'error': 'Session not found'})}\n\n"
                return
            
            # Add user message to session
            from models import Message
            from datetime import datetime
            
            user_msg = Message(role="user", text=message)
            session["messages"].append(user_msg.dict())
            
            # Extract entities
            entities = ner_service.extract_entities(message)
            
            # Update entities in session
            if entities.get("name"):
                session["extracted_entities"]["contact"]["name"] = entities["name"]
            if entities.get("email"):
                session["extracted_entities"]["contact"]["email"] = entities["email"]
            if entities.get("phone"):
                session["extracted_entities"]["contact"]["phone"] = entities["phone"]
            
            # Generate streaming response
            llm = get_llm_service()
            context = " ".join([msg.get("text", "") for msg in session["messages"][-10:]])
            
            messages = [
                {"role": "system", "content": "You are a resume consultant. Ask follow-up questions to gather work experience, education, skills, and contact info."},
                {"role": "user", "content": f"Context: {context}\\nUser: {message}"}
            ]
            
            # Simulate streaming (OpenAI streaming would require different implementation)
            response_text = llm.chat_completion(messages, temperature=0.7)
            
            # Stream response word by word
            words = response_text.split()
            full_response = ""
            
            for i, word in enumerate(words):
                full_response += word + " "
                yield f"data: {json.dumps({'token': word, 'partial': full_response.strip()})}\n\n"
                await asyncio.sleep(0.1)  # Simulate typing delay
            
            # Send final message
            bot_msg = Message(role="assistant", text=response_text)
            session["messages"].append(bot_msg.dict())
            
            # Update session in database
            await sessions_collection.update_one(
                {"session_id": session_id},
                {"$set": {
                    "messages": session["messages"],
                    "extracted_entities": session["extracted_entities"],
                    "updated_at": datetime.utcnow()
                }}
            )
            
            yield f"data: {json.dumps({'complete': True, 'full_text': response_text})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )

@router.post("/transcribe")
async def transcribe_audio():
    """Placeholder for server-side speech-to-text"""
    # Would integrate with services like OpenAI Whisper, Google Speech-to-Text, etc.
    return {"text": "Server-side transcription not implemented yet"}
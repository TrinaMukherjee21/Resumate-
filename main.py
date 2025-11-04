from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from api.session_endpoints import router as session_router
from api.export_endpoints import router as export_router
from api.user_endpoints import router as user_router
from api.resume_endpoints import router as resume_router
from api.streaming_endpoints import router as streaming_router
from extended_features import ExtendedFeatures
from services.auth_service import AuthService
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Resumate", description="Conversational Resume Builder")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(session_router, prefix="/api")
app.include_router(export_router, prefix="/api")
app.include_router(user_router, prefix="/api/auth")
app.include_router(resume_router, prefix="/api")
app.include_router(streaming_router, prefix="/api")

# Initialize services
features = ExtendedFeatures(os.getenv("OPENAI_API_KEY"))
auth_service = AuthService(os.getenv("SECRET_KEY", "your-secret-key"))


# ---------- FRONTEND ROUTES ----------
def render_html(file_path: str) -> HTMLResponse:
    """Safely read HTML file with UTF-8 encoding."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return HTMLResponse(f.read())
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"{file_path} not found")
    except UnicodeDecodeError:
        raise HTTPException(status_code=500, detail=f"Encoding error in {file_path}")


@app.get("/", response_class=HTMLResponse)
async def root():
    return render_html("static/landing.html")


@app.get("/login", response_class=HTMLResponse)
async def login():
    return render_html("static/login.html")


@app.get("/register", response_class=HTMLResponse)
async def register():
    return render_html("static/register.html")


@app.get("/chat-app", response_class=HTMLResponse)
async def chat_app():
    return render_html("static/chat-app.html")


@app.get("/chat", response_class=HTMLResponse)
async def chat_mvp():
    return render_html("static/chat.html")


@app.get("/chat-streaming", response_class=HTMLResponse)
async def chat_streaming():
    return render_html("static/chat-streaming.html")

@app.get("/templates", response_class=HTMLResponse)
async def templates():
    return render_html("static/templates.html")


# ---------- TEMPLATE ENDPOINTS ----------
@app.get("/api/templates")
async def get_templates():
    from services.resume_templates import ResumeTemplates
    templates = ResumeTemplates()
    return {"templates": templates.get_available_templates()}

@app.get("/api/resume/{session_id}/download/{template_id}")
async def download_resume_with_template(session_id: str, template_id: str = "modern"):
    from database import sessions_collection
    from services.resume_templates import ResumeTemplates
    from fastapi import Response
    import weasyprint
    
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get resume data from session
    resume_data = {
        "name": session.get("extracted_entities", {}).get("contact", {}).get("name"),
        "email": session.get("extracted_entities", {}).get("contact", {}).get("email"),
        "phone": session.get("extracted_entities", {}).get("contact", {}).get("phone"),
        "location": session.get("extracted_entities", {}).get("contact", {}).get("location"),
        "degree": session.get("extracted_entities", {}).get("education", [{}])[0].get("degree") if session.get("extracted_entities", {}).get("education") else None,
        "university": session.get("extracted_entities", {}).get("education", [{}])[0].get("university") if session.get("extracted_entities", {}).get("education") else None,
        "graduation_year": session.get("extracted_entities", {}).get("education", [{}])[0].get("graduation_year") if session.get("extracted_entities", {}).get("education") else None,
        "gpa": session.get("extracted_entities", {}).get("education", [{}])[0].get("gpa") if session.get("extracted_entities", {}).get("education") else None,
        "experience": session.get("extracted_entities", {}).get("experience", []),
        "projects": session.get("extracted_entities", {}).get("projects", []),
        "programming_languages": session.get("extracted_entities", {}).get("skills", [])[:5],
        "frameworks": [],
        "tools": []
    }
    
    # Generate HTML resume with selected template
    templates = ResumeTemplates()
    html_content = templates.generate_resume(template_id, resume_data)
    
    # Convert to PDF
    pdf = weasyprint.HTML(string=html_content).write_pdf()
    
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={resume_data.get('name', 'resume').replace(' ', '_')}_{template_id}.pdf"}
    )

@app.post("/api/resume/{session_id}/customize")
async def customize_resume(session_id: str, request: dict):
    from database import sessions_collection
    
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Update resume data with customizations
    customizations = request.get("customizations", {})
    
    # Apply customizations to extracted entities
    if "contact" in customizations:
        session["extracted_entities"]["contact"].update(customizations["contact"])
    
    if "experience" in customizations:
        session["extracted_entities"]["experience"] = customizations["experience"]
    
    if "projects" in customizations:
        session["extracted_entities"]["projects"] = customizations["projects"]
    
    if "skills" in customizations:
        session["extracted_entities"]["skills"] = customizations["skills"]
    
    await sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {"extracted_entities": session["extracted_entities"]}}
    )
    
    return {"status": "updated", "message": "Resume customizations applied successfully"}

# ---------- EXTENDED FEATURE ENDPOINTS ----------
@app.post("/api/tailor/{session_id}")
async def tailor_resume(session_id: str, request: dict):
    from database import sessions_collection
    from models import ResumeData

    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")

    data = ResumeData(**session["extracted_data"])
    tailored_data = features.tailor_resume(data, request["job_description"])

    await sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {"extracted_data": tailored_data.dict()}}
    )

    return tailored_data


@app.get("/api/cover-letter/{session_id}/download")
async def download_cover_letter(session_id: str):
    from database import sessions_collection
    from models import ResumeData
    from fastapi import Response
    import weasyprint

    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")

    data = ResumeData(**session["extracted_data"])
    cover_letter = features.generate_cover_letter(data)

    html = f"<html><body style='font-family: Arial; margin: 40px; line-height: 1.6;'><pre>{cover_letter}</pre></body></html>"
    pdf = weasyprint.HTML(string=html).write_pdf()

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=cover_letter.pdf"}
    )


@app.get("/api/interview-prep/{session_id}")
async def get_interview_prep(session_id: str):
    from database import sessions_collection
    from models import ResumeData

    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")

    data = ResumeData(**session["extracted_data"])
    questions = features.get_interview_questions(data)

    return {"questions": questions}


@app.post("/api/normalize-skills/{session_id}")
async def normalize_skills(session_id: str):
    from database import sessions_collection
    from models import ResumeData

    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")

    data = ResumeData(**session["extracted_data"])
    normalized_skills = features.normalize_skills(data.skills)
    data.skills = normalized_skills

    await sessions_collection.update_one(
        {"session_id": session_id},
        {"$set": {"extracted_data": data.dict()}}
    )

    return {"status": "normalized", "skills": normalized_skills}


if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading

    def open_browser():
        # open after short delay so server starts first
        webbrowser.open_new("http://127.0.0.1:8000")

    threading.Timer(2.0, open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=8000)

   
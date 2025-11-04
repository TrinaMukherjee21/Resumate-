from fastapi import APIRouter, HTTPException, Response
from database import sessions_collection
from models import ResumeData
from services.export_service import ExportService

router = APIRouter()
export_service = ExportService()

@router.get("/resume/{session_id}/preview")
async def preview_resume(session_id: str):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")
    
    data = ResumeData(**session["extracted_data"])
    html = export_service._render_html(data)
    return Response(content=html, media_type="text/html")

@router.get("/resume/{session_id}/download")
async def download_resume_pdf(session_id: str):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")
    
    data = ResumeData(**session["extracted_data"])
    pdf = export_service.generate_pdf(data)
    
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=resume.pdf"}
    )

@router.get("/resume/{session_id}/download-docx")
async def download_resume_docx(session_id: str):
    session = await sessions_collection.find_one({"session_id": session_id})
    if not session or not session.get("extracted_data"):
        raise HTTPException(status_code=404, detail="Resume data not found")
    
    data = ResumeData(**session["extracted_data"])
    docx = export_service.generate_docx(data)
    
    return Response(
        content=docx,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=resume.docx"}
    )
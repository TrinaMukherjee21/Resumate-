import openai
import json
from models import ResumeData
from typing import List

class ExtendedFeatures:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        
    def tailor_resume(self, resume_data: ResumeData, job_description: str) -> ResumeData:
        prompt = f"""Tailor this resume for the job description. Emphasize relevant skills and experience.

Resume: {resume_data.json()}
Job Description: {job_description}

Return updated resume JSON with same structure but tailored content:"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        try:
            data = json.loads(response.choices[0].message.content)
            return ResumeData(**data)
        except:
            return resume_data
    
    def generate_cover_letter(self, resume_data: ResumeData, job_description: str = "") -> str:
        prompt = f"""Generate a professional cover letter based on this resume data:

Resume: {resume_data.json()}
Job Description: {job_description}

Write a compelling cover letter:"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=500
        )
        
        return response.choices[0].message.content.strip()
    
    def get_interview_questions(self, resume_data: ResumeData) -> List[str]:
        prompt = f"""Based on this resume, suggest 5 interview questions the candidate should prepare for:

Resume: {resume_data.json()}

Return as JSON array of questions:"""
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=300
        )
        
        try:
            return json.loads(response.choices[0].message.content)
        except:
            return ["Tell me about yourself", "What are your strengths?", "Why do you want this role?"]
    
    def normalize_skills(self, skills: List[str]) -> List[str]:
        # Simple skill normalization mapping
        skill_mapping = {
            "js": "JavaScript", "javascript": "JavaScript",
            "py": "Python", "python": "Python",
            "react": "React.js", "reactjs": "React.js",
            "node": "Node.js", "nodejs": "Node.js",
            "aws": "Amazon Web Services", "amazon web services": "Amazon Web Services",
            "ml": "Machine Learning", "ai": "Artificial Intelligence",
            "sql": "SQL", "mysql": "MySQL", "postgres": "PostgreSQL"
        }
        
        normalized = []
        for skill in skills:
            normalized_skill = skill_mapping.get(skill.lower(), skill)
            if normalized_skill not in normalized:
                normalized.append(normalized_skill)
        
        return normalized
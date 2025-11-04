import openai
import json
from models import ResumeData

class ResumeExtractor:
    def __init__(self, api_key: str):
        openai.api_key = api_key
        
    def extract_entities(self, conversation_text: str) -> ResumeData:
        prompt = f"""Extract resume information from this conversation. Return JSON:
{{
  "name": "Full Name",
  "email": "email@example.com", 
  "phone": "phone number",
  "location": "City, State",
  "experience": [{{"company": "Company", "role": "Role", "start_date": "Start", "end_date": "End", "bullets": ["achievement 1", "achievement 2"]}}],
  "education": [{{"school": "School", "degree": "Degree", "field": "Field", "year": "Year"}}],
  "skills": ["skill1", "skill2"]
}}

Conversation: {conversation_text}"""
        
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        
        try:
            data = json.loads(response.choices[0].message.content)
            return ResumeData(**data)
        except:
            return ResumeData()
    
    def generate_response(self, message: str, context: str = "") -> str:
        prompt = f"""You are a resume consultant. Ask follow-up questions to gather:
- Work experience, education, skills, contact info

Context: {context}
User: {message}

Ask one focused question:"""
        
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=100
        )
        
        return response.choices[0].message.content.strip()
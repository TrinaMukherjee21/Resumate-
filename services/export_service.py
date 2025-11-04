import weasyprint
from docx import Document
from docx.shared import Inches
from jinja2 import Template
from models import ResumeData
from typing import Union

class ExportService:
    def __init__(self):
        self.html_template = self._get_html_template()
    
    def generate_pdf(self, data: ResumeData) -> bytes:
        html = self._render_html(data)
        return weasyprint.HTML(string=html).write_pdf()
    
    def generate_docx(self, data: ResumeData) -> bytes:
        doc = Document()
        
        # Header
        header = doc.add_heading(data.name or "Your Name", 0)
        header.alignment = 1  # Center alignment
        
        contact = doc.add_paragraph()
        contact.alignment = 1
        contact.add_run(f"{data.email or 'email@example.com'} | {data.phone or '(555) 123-4567'} | {data.location or 'City, State'}")
        
        # Experience
        if data.experience:
            doc.add_heading('Experience', level=1)
            for job in data.experience:
                job_header = doc.add_paragraph()
                job_header.add_run(f"{job.get('role', 'Role')} - {job.get('company', 'Company')}").bold = True
                doc.add_paragraph(f"{job.get('start_date', 'Start')} - {job.get('end_date', 'End')}")
                
                if job.get('bullets'):
                    for bullet in job['bullets']:
                        doc.add_paragraph(bullet, style='List Bullet')
        
        # Education
        if data.education:
            doc.add_heading('Education', level=1)
            for edu in data.education:
                edu_header = doc.add_paragraph()
                edu_header.add_run(f"{edu.get('degree', 'Degree')} in {edu.get('field', 'Field')}").bold = True
                doc.add_paragraph(f"{edu.get('school', 'School')} - {edu.get('year', 'Year')}")
        
        # Skills
        if data.skills:
            doc.add_heading('Skills', level=1)
            skills_text = ", ".join(data.skills)
            doc.add_paragraph(skills_text)
        
        # Save to bytes
        from io import BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _render_html(self, data: ResumeData) -> str:
        template = Template(self.html_template)
        return template.render(data=data)
    
    def _get_html_template(self) -> str:
        return """
<!DOCTYPE html>
<html>
<head>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.4; }
        .header { text-align: center; border-bottom: 2px solid #333; padding-bottom: 10px; margin-bottom: 20px; }
        .name { font-size: 24px; font-weight: bold; margin-bottom: 5px; }
        .contact { font-size: 12px; color: #666; }
        .section { margin: 20px 0; }
        .section-title { font-size: 16px; font-weight: bold; border-bottom: 1px solid #ccc; margin-bottom: 10px; }
        .job { margin-bottom: 15px; }
        .job-header { font-weight: bold; }
        .job-details { font-style: italic; color: #666; font-size: 12px; }
        ul { margin: 5px 0; padding-left: 20px; }
        .skills { display: flex; flex-wrap: wrap; gap: 10px; }
        .skill { background: #f0f0f0; padding: 3px 8px; border-radius: 3px; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <div class="name">{{ data.name or "Your Name" }}</div>
        <div class="contact">{{ data.email or "email@example.com" }} | {{ data.phone or "(555) 123-4567" }} | {{ data.location or "City, State" }}</div>
    </div>
    
    {% if data.experience %}
    <div class="section">
        <div class="section-title">EXPERIENCE</div>
        {% for job in data.experience %}
        <div class="job">
            <div class="job-header">{{ job.role }} - {{ job.company }}</div>
            <div class="job-details">{{ job.start_date }} - {{ job.end_date }}</div>
            {% if job.bullets %}
            <ul>{% for bullet in job.bullets %}<li>{{ bullet }}</li>{% endfor %}</ul>
            {% endif %}
        </div>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if data.education %}
    <div class="section">
        <div class="section-title">EDUCATION</div>
        {% for edu in data.education %}
        <div class="job">
            <div class="job-header">{{ edu.degree }} in {{ edu.field }}</div>
            <div class="job-details">{{ edu.school }} - {{ edu.year }}</div>
        </div>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if data.skills %}
    <div class="section">
        <div class="section-title">SKILLS</div>
        <div class="skills">{% for skill in data.skills %}<span class="skill">{{ skill }}</span>{% endfor %}</div>
    </div>
    {% endif %}
</body>
</html>"""
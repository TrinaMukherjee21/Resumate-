from jinja2 import Template
import weasyprint
from models import ResumeData

class ResumeGenerator:
    def generate_html(self, data: ResumeData) -> str:
        template = Template("""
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
</html>""")
        return template.render(data=data)
    
    def generate_pdf(self, data: ResumeData) -> bytes:
        html = self.generate_html(data)
        return weasyprint.HTML(string=html).write_pdf()
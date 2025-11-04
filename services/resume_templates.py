from typing import Dict, List
import re

class ResumeTemplates:
    def __init__(self):
        self.templates = {
            'modern': self._modern_template,
            'classic': self._classic_template,
            'creative': self._creative_template,
            'minimal': self._minimal_template,
            'professional': self._professional_template
        }
    
    def get_available_templates(self) -> List[Dict]:
        """Get list of available templates with previews"""
        return [
            {
                'id': 'modern',
                'name': 'Modern',
                'description': 'Clean, contemporary design with accent colors',
                'best_for': 'Tech, Startups, Creative roles'
            },
            {
                'id': 'classic',
                'name': 'Classic',
                'description': 'Traditional, professional layout',
                'best_for': 'Corporate, Finance, Legal'
            },
            {
                'id': 'creative',
                'name': 'Creative',
                'description': 'Bold design with visual elements',
                'best_for': 'Design, Marketing, Media'
            },
            {
                'id': 'minimal',
                'name': 'Minimal',
                'description': 'Simple, clean, distraction-free',
                'best_for': 'Academic, Research, Consulting'
            },
            {
                'id': 'professional',
                'name': 'Professional',
                'description': 'Polished, executive-level design',
                'best_for': 'Management, Executive, Senior roles'
            }
        ]
    
    def generate_resume(self, template_id: str, resume_data: Dict) -> str:
        """Generate HTML resume with selected template"""
        if template_id not in self.templates:
            template_id = 'modern'
        
        # Enhance resume data with intelligent improvements
        enhanced_data = self._enhance_resume_data(resume_data)
        
        # Generate HTML using selected template
        return self.templates[template_id](enhanced_data)
    
    def _enhance_resume_data(self, data: Dict) -> Dict:
        """Intelligently enhance and polish resume data"""
        enhanced = data.copy()
        
        # Enhance experience descriptions
        if 'experience' in enhanced and enhanced['experience']:
            enhanced['experience'] = [self._enhance_experience(exp) for exp in enhanced['experience']]
        
        # Enhance project descriptions
        if 'projects' in enhanced and enhanced['projects']:
            enhanced['projects'] = [self._enhance_project(proj) for proj in enhanced['projects']]
        
        # Add professional summary if missing
        if 'summary' not in enhanced:
            enhanced['summary'] = self._generate_summary(enhanced)
        
        # Enhance skills organization
        if 'programming_languages' in enhanced:
            enhanced['skills_organized'] = self._organize_skills(enhanced)
        
        return enhanced
    
    def _enhance_experience(self, exp: Dict) -> Dict:
        """Enhance work experience with professional language"""
        enhanced_exp = exp.copy()
        
        # Enhance responsibilities with action verbs
        if 'responsibilities' in enhanced_exp:
            enhanced_exp['responsibilities'] = self._enhance_responsibilities(enhanced_exp['responsibilities'])
        
        # Add achievements if missing
        if 'achievements' not in enhanced_exp and 'responsibilities' in enhanced_exp:
            enhanced_exp['achievements'] = self._extract_achievements(enhanced_exp['responsibilities'])
        
        return enhanced_exp
    
    def _enhance_project(self, proj: Dict) -> Dict:
        """Enhance project descriptions"""
        enhanced_proj = proj.copy()
        
        # Enhance project details
        if 'details' in enhanced_proj:
            enhanced_proj['details'] = self._enhance_project_details(enhanced_proj['details'])
        
        # Add impact if missing
        if 'impact' not in enhanced_proj:
            enhanced_proj['impact'] = self._generate_project_impact(enhanced_proj)
        
        return enhanced_proj
    
    def _enhance_responsibilities(self, responsibilities: str) -> List[str]:
        """Convert responsibilities to professional bullet points"""
        # Split into sentences and enhance each
        sentences = re.split(r'[.!?]+', responsibilities)
        enhanced = []
        
        action_verbs = {
            'built': 'Developed', 'made': 'Created', 'worked on': 'Collaborated on',
            'helped': 'Assisted in', 'did': 'Executed', 'used': 'Utilized',
            'learned': 'Acquired expertise in', 'improved': 'Enhanced'
        }
        
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence:
                # Replace weak verbs with strong action verbs
                for weak, strong in action_verbs.items():
                    sentence = re.sub(rf'\b{weak}\b', strong, sentence, flags=re.IGNORECASE)
                
                # Ensure it starts with action verb
                if not sentence[0].isupper():
                    sentence = sentence.capitalize()
                
                enhanced.append(sentence)
        
        return enhanced[:4]  # Limit to 4 key points
    
    def _generate_summary(self, data: Dict) -> str:
        """Generate professional summary based on user data"""
        degree = data.get('degree', 'Computer Science')
        experience_count = len(data.get('experience', []))
        skills = data.get('programming_languages', [])
        
        if experience_count == 0:
            return f"Motivated {degree} student with strong technical skills in {', '.join(skills[:3])}. Passionate about technology and eager to contribute to innovative projects."
        else:
            return f"Results-driven professional with {experience_count}+ years of experience in {degree.lower()}. Proficient in {', '.join(skills[:3])} with a proven track record of delivering high-quality solutions."
    
    def _organize_skills(self, data: Dict) -> Dict:
        """Organize skills into categories"""
        return {
            'Programming Languages': data.get('programming_languages', []),
            'Frameworks & Libraries': data.get('frameworks', []),
            'Tools & Technologies': data.get('tools', []),
            'Databases': [skill for skill in data.get('tools', []) if 'sql' in skill.lower() or 'mongo' in skill.lower()]
        }
    
    def _modern_template(self, data: Dict) -> str:
        """Modern template with clean design and accent colors"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background: #f8f9fa; }}
                .container {{ max-width: 800px; margin: 0 auto; background: white; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 2.5em; font-weight: 300; }}
                .header p {{ margin: 10px 0 0 0; font-size: 1.2em; opacity: 0.9; }}
                .contact {{ display: flex; justify-content: center; gap: 30px; margin-top: 20px; }}
                .contact span {{ font-size: 0.9em; }}
                .content {{ padding: 40px; }}
                .section {{ margin-bottom: 40px; }}
                .section h2 {{ color: #667eea; border-bottom: 2px solid #667eea; padding-bottom: 10px; margin-bottom: 20px; }}
                .experience-item, .project-item {{ margin-bottom: 25px; }}
                .experience-item h3 {{ color: #333; margin-bottom: 5px; }}
                .experience-meta {{ color: #666; font-style: italic; margin-bottom: 10px; }}
                .skills-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }}
                .skill-category h4 {{ color: #667eea; margin-bottom: 10px; }}
                .skill-tags {{ display: flex; flex-wrap: wrap; gap: 8px; }}
                .skill-tag {{ background: #e3f2fd; color: #1976d2; padding: 4px 12px; border-radius: 20px; font-size: 0.9em; }}
                ul {{ list-style: none; padding: 0; }}
                li {{ margin-bottom: 8px; position: relative; padding-left: 20px; }}
                li:before {{ content: "▸"; color: #667eea; font-weight: bold; position: absolute; left: 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{data.get('name', 'Your Name')}</h1>
                    <p>{data.get('summary', 'Professional Summary')}</p>
                    <div class="contact">
                        <span>📧 {data.get('email', 'email@example.com')}</span>
                        <span>📱 {data.get('phone', '(555) 123-4567')}</span>
                        <span>📍 {data.get('location', 'City, State')}</span>
                    </div>
                </div>
                <div class="content">
                    {self._render_education_section(data)}
                    {self._render_experience_section(data)}
                    {self._render_projects_section(data)}
                    {self._render_skills_section(data)}
                </div>
            </div>
        </body>
        </html>
        """
    
    def _classic_template(self, data: Dict) -> str:
        """Classic professional template"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: 'Times New Roman', serif; margin: 0; padding: 20px; background: white; }}
                .container {{ max-width: 800px; margin: 0 auto; }}
                .header {{ text-align: center; border-bottom: 3px solid #333; padding-bottom: 20px; margin-bottom: 30px; }}
                .header h1 {{ margin: 0; font-size: 2.2em; color: #333; }}
                .header p {{ margin: 10px 0; color: #666; }}
                .contact {{ margin-top: 15px; }}
                .section {{ margin-bottom: 30px; }}
                .section h2 {{ color: #333; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid #333; padding-bottom: 5px; }}
                .experience-item {{ margin-bottom: 20px; }}
                .experience-item h3 {{ margin-bottom: 5px; }}
                .experience-meta {{ font-style: italic; color: #666; }}
                ul {{ margin: 10px 0; }}
                li {{ margin-bottom: 5px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{data.get('name', 'Your Name')}</h1>
                    <p>{data.get('summary', 'Professional Summary')}</p>
                    <div class="contact">
                        {data.get('email', 'email@example.com')} | {data.get('phone', '(555) 123-4567')} | {data.get('location', 'City, State')}
                    </div>
                </div>
                {self._render_education_section(data)}
                {self._render_experience_section(data)}
                {self._render_projects_section(data)}
                {self._render_skills_section(data)}
            </div>
        </body>
        </html>
        """
    
    def _creative_template(self, data: Dict) -> str:
        """Creative template with visual elements"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: 'Arial', sans-serif; margin: 0; padding: 0; background: linear-gradient(45deg, #ff6b6b, #4ecdc4); }}
                .container {{ max-width: 900px; margin: 20px auto; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 50px; position: relative; }}
                .header::before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="20" cy="20" r="2" fill="rgba(255,255,255,0.1)"/><circle cx="80" cy="40" r="3" fill="rgba(255,255,255,0.1)"/><circle cx="40" cy="80" r="2" fill="rgba(255,255,255,0.1)"/></svg>'); }}
                .header h1 {{ margin: 0; font-size: 3em; font-weight: bold; position: relative; z-index: 1; }}
                .header p {{ margin: 15px 0 0 0; font-size: 1.3em; position: relative; z-index: 1; }}
                .content {{ padding: 40px; }}
                .section {{ margin-bottom: 40px; }}
                .section h2 {{ color: #667eea; font-size: 1.8em; margin-bottom: 20px; position: relative; }}
                .section h2::after {{ content: ''; position: absolute; bottom: -5px; left: 0; width: 50px; height: 3px; background: linear-gradient(to right, #667eea, #764ba2); }}
                .skills-visual {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; }}
                .skill-item {{ background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 15px; border-radius: 10px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{data.get('name', 'Your Name')}</h1>
                    <p>{data.get('summary', 'Creative Professional')}</p>
                </div>
                <div class="content">
                    {self._render_education_section(data)}
                    {self._render_experience_section(data)}
                    {self._render_projects_section(data)}
                    {self._render_skills_section(data)}
                </div>
            </div>
        </body>
        </html>
        """
    
    def _minimal_template(self, data: Dict) -> str:
        """Minimal, clean template"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: 'Helvetica Neue', Arial, sans-serif; margin: 0; padding: 40px; background: white; color: #333; line-height: 1.6; }}
                .container {{ max-width: 700px; margin: 0 auto; }}
                .header {{ margin-bottom: 50px; }}
                .header h1 {{ margin: 0; font-size: 2.5em; font-weight: 300; }}
                .header p {{ margin: 10px 0; color: #666; }}
                .section {{ margin-bottom: 40px; }}
                .section h2 {{ font-size: 1.2em; text-transform: uppercase; letter-spacing: 2px; color: #333; margin-bottom: 20px; }}
                .experience-item {{ margin-bottom: 25px; }}
                .experience-item h3 {{ font-weight: 600; margin-bottom: 5px; }}
                .experience-meta {{ color: #999; font-size: 0.9em; }}
                ul {{ list-style: none; padding: 0; }}
                li {{ margin-bottom: 5px; }}
                li:before {{ content: "—"; margin-right: 10px; color: #ccc; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{data.get('name', 'Your Name')}</h1>
                    <p>{data.get('email', 'email@example.com')} • {data.get('phone', '(555) 123-4567')} • {data.get('location', 'City, State')}</p>
                    <p>{data.get('summary', 'Professional Summary')}</p>
                </div>
                {self._render_education_section(data)}
                {self._render_experience_section(data)}
                {self._render_projects_section(data)}
                {self._render_skills_section(data)}
            </div>
        </body>
        </html>
        """
    
    def _professional_template(self, data: Dict) -> str:
        """Professional executive template"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>{data.get('name', 'Resume')}</title>
            <style>
                body {{ font-family: 'Georgia', serif; margin: 0; padding: 20px; background: #f5f5f5; }}
                .container {{ max-width: 800px; margin: 0 auto; background: white; box-shadow: 0 0 30px rgba(0,0,0,0.1); }}
                .header {{ background: #2c3e50; color: white; padding: 40px; }}
                .header h1 {{ margin: 0; font-size: 2.8em; font-weight: normal; }}
                .header p {{ margin: 15px 0 0 0; font-size: 1.1em; opacity: 0.9; }}
                .content {{ padding: 40px; }}
                .section {{ margin-bottom: 35px; }}
                .section h2 {{ color: #2c3e50; font-size: 1.4em; margin-bottom: 20px; text-transform: uppercase; letter-spacing: 1px; }}
                .two-column {{ display: grid; grid-template-columns: 1fr 1fr; gap: 40px; }}
                .experience-item {{ margin-bottom: 25px; padding-bottom: 20px; border-bottom: 1px solid #eee; }}
                .experience-item:last-child {{ border-bottom: none; }}
                .experience-item h3 {{ color: #2c3e50; margin-bottom: 5px; }}
                .experience-meta {{ color: #7f8c8d; font-style: italic; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>{data.get('name', 'Your Name')}</h1>
                    <p>{data.get('summary', 'Executive Professional')}</p>
                    <p>{data.get('email', 'email@example.com')} | {data.get('phone', '(555) 123-4567')} | {data.get('location', 'City, State')}</p>
                </div>
                <div class="content">
                    {self._render_education_section(data)}
                    {self._render_experience_section(data)}
                    {self._render_projects_section(data)}
                    {self._render_skills_section(data)}
                </div>
            </div>
        </body>
        </html>
        """
    
    def _render_education_section(self, data: Dict) -> str:
        """Render education section"""
        if not data.get('degree'):
            return ""
        
        return f"""
        <div class="section">
            <h2>Education</h2>
            <div class="experience-item">
                <h3>{data.get('degree', 'Degree')}</h3>
                <div class="experience-meta">{data.get('university', 'University')} • {data.get('graduation_year', 'Year')}</div>
                {f'<p>GPA: {data["gpa"]}</p>' if data.get('gpa') else ''}
            </div>
        </div>
        """
    
    def _render_experience_section(self, data: Dict) -> str:
        """Render experience section"""
        if not data.get('experience'):
            return ""
        
        experience_html = '<div class="section"><h2>Experience</h2>'
        for exp in data['experience']:
            responsibilities = exp.get('responsibilities', [])
            if isinstance(responsibilities, str):
                responsibilities = [responsibilities]
            
            experience_html += f"""
            <div class="experience-item">
                <h3>{exp.get('position', 'Position')} - {exp.get('company', 'Company')}</h3>
                <div class="experience-meta">{exp.get('duration', 'Duration')}</div>
                <ul>
                    {''.join([f'<li>{resp}</li>' for resp in responsibilities[:4]])}
                </ul>
            </div>
            """
        experience_html += '</div>'
        return experience_html
    
    def _render_projects_section(self, data: Dict) -> str:
        """Render projects section"""
        if not data.get('projects'):
            return ""
        
        projects_html = '<div class="section"><h2>Projects</h2>'
        for proj in data['projects']:
            projects_html += f"""
            <div class="project-item">
                <h3>{proj.get('name', 'Project')}</h3>
                <p>{proj.get('details', proj.get('description', 'Project description'))}</p>
                {f'<p><strong>Technologies:</strong> {", ".join(proj["technologies"])}</p>' if proj.get('technologies') else ''}
            </div>
            """
        projects_html += '</div>'
        return projects_html
    
    def _render_skills_section(self, data: Dict) -> str:
        """Render skills section"""
        skills_organized = data.get('skills_organized', {})
        if not skills_organized:
            return ""
        
        skills_html = '<div class="section"><h2>Technical Skills</h2><div class="skills-grid">'
        for category, skills in skills_organized.items():
            if skills:
                skills_html += f"""
                <div class="skill-category">
                    <h4>{category}</h4>
                    <div class="skill-tags">
                        {''.join([f'<span class="skill-tag">{skill}</span>' for skill in skills])}
                    </div>
                </div>
                """
        skills_html += '</div></div>'
        return skills_html
    
    def _extract_achievements(self, responsibilities: str) -> List[str]:
        """Extract achievements from responsibilities"""
        # Simple achievement extraction logic
        achievement_keywords = ['improved', 'increased', 'reduced', 'achieved', 'delivered', 'implemented']
        sentences = re.split(r'[.!?]+', responsibilities)
        achievements = []
        
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in achievement_keywords):
                achievements.append(sentence.strip())
        
        return achievements[:2]  # Return top 2 achievements
    
    def _enhance_project_details(self, details: str) -> str:
        """Enhance project details with professional language"""
        # Add impact-focused language
        enhanced = details
        replacements = {
            'made': 'developed',
            'built': 'engineered',
            'created': 'designed and implemented',
            'used': 'leveraged'
        }
        
        for old, new in replacements.items():
            enhanced = re.sub(rf'\b{old}\b', new, enhanced, flags=re.IGNORECASE)
        
        return enhanced
    
    def _generate_project_impact(self, proj: Dict) -> str:
        """Generate project impact statement"""
        technologies = proj.get('technologies', [])
        if technologies:
            return f"Demonstrated proficiency in {', '.join(technologies[:3])} and modern development practices."
        return "Showcased technical problem-solving and development skills."
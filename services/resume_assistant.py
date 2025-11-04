from typing import Dict, List, Optional
import re
import random
from difflib import SequenceMatcher

class ResumeAssistant:
    def __init__(self):
        self.resume_sections = {
            'personal_info': ['name', 'email', 'phone', 'location'],
            'education': ['degree', 'university', 'graduation_year', 'gpa'],
            'experience': ['company', 'position', 'duration', 'responsibilities'],
            'projects': ['project_name', 'technologies', 'description', 'outcomes'],
            'skills': ['programming_languages', 'frameworks', 'tools', 'certifications']
        }
        
    def get_next_question(self, session_data: Dict, user_message: str) -> str:
        """Generate the next question based on current progress and user input"""
        
        # Initialize session state if not exists
        if 'current_section' not in session_data:
            session_data['current_section'] = 'personal_info'
            session_data['collected_data'] = {}
            session_data['section_progress'] = {}
        
        current_section = session_data['current_section']
        collected_data = session_data['collected_data']
        
        # Auto-correct and clean user input
        corrected_message = self._auto_correct_message(user_message)
        
        # Process user input and extract information
        self._extract_info_from_message(corrected_message, collected_data, current_section)
        
        # Determine next question based on current section and progress
        if current_section == 'personal_info':
            response = self._handle_personal_info(collected_data, user_message)
            # Check if we have all personal info to move to education
            if all(key in collected_data for key in ['name', 'email', 'phone', 'location']):
                session_data['current_section'] = 'education'
            return response
        elif current_section == 'education':
            response = self._handle_education(collected_data, user_message)
            if 'experience' in response.lower():
                session_data['current_section'] = 'experience'
            return response
        elif current_section == 'experience':
            response = self._handle_experience(collected_data, user_message)
            if 'projects' in response.lower():
                session_data['current_section'] = 'projects'
            return response
        elif current_section == 'projects':
            response = self._handle_projects(collected_data, user_message)
            if 'skills' in response.lower():
                session_data['current_section'] = 'skills'
            return response
        elif current_section == 'skills':
            response = self._handle_skills(collected_data, user_message)
            if 'complete' in response.lower():
                session_data['current_section'] = 'complete'
            return response
        else:
            return self._handle_completion(collected_data)
    
    def _extract_info_from_message(self, message: str, collected_data: Dict, section: str):
        """Extract relevant information from user message"""
        message_lower = message.lower().strip()
        
        # Extract email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', message)
        if email_match:
            collected_data['email'] = email_match.group()
        
        # Extract phone
        phone_match = re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', message)
        if phone_match:
            collected_data['phone'] = phone_match.group()
        
        # Extract name - much more flexible approach
        if 'name' not in collected_data and section == 'personal_info':
            # Remove common phrases and extract name
            clean_msg = message
            for phrase in ['hi,', 'hi', 'hello,', 'hello', 'my name is', 'i am', "i'm", 'call me', 'my full name is', 'name:', 'full name:']:
                clean_msg = re.sub(phrase, '', clean_msg, flags=re.IGNORECASE).strip()
            
            # Remove leading commas and spaces
            clean_msg = clean_msg.lstrip(', ').strip()
            
            # Extract name patterns - more flexible
            words = clean_msg.strip().split()
            if len(words) >= 1:
                # Single word names or multiple words
                name_words = []
                for word in words:
                    # Check if word looks like a name (alphabetic, possibly with apostrophes/hyphens)
                    if re.match(r"^[A-Za-z][A-Za-z'\-]*$", word):
                        name_words.append(word)
                    if len(name_words) >= 3:  # Limit to 3 words max
                        break
                
                if name_words:
                    collected_data['name'] = ' '.join(name_words).title()
        
        # Extract location when in personal_info section and asking for location
        if 'location' not in collected_data and section == 'personal_info':
            if 'name' in collected_data and 'email' in collected_data and 'phone' in collected_data:
                # We're at the location question, store the message as location
                collected_data['location'] = message.strip()
        
        # Extract GPA
        gpa_match = re.search(r'\b[0-4]\.[0-9]{1,2}\b', message)
        if gpa_match:
            collected_data['gpa'] = gpa_match.group()
        
        # Extract year and degree info for education section
        if section == 'education':
            year_match = re.search(r'\b20[0-9]{2}\b', message)
            if year_match:
                collected_data['graduation_year'] = year_match.group()
            
            # Extract degree if not already present
            if 'degree' not in collected_data:
                degree = self._extract_degree(message)
                if degree and degree != message.strip():
                    collected_data['degree'] = degree
            
            # Extract university if not already present
            if 'university' not in collected_data and 'degree' in collected_data:
                # Clean university name
                university = message.strip()
                for phrase in ['university is', 'college is', 'i study at', 'i attend', 'studying at']:
                    university = re.sub(phrase, '', university, flags=re.IGNORECASE).strip()
                if university and len(university) > 3:
                    collected_data['university'] = university
    
    def _handle_personal_info(self, collected_data: Dict, message: str) -> str:
        import random
        
        if 'name' not in collected_data:
            greetings = [
                "Hey there! 👋 I'm excited to help you create an amazing resume! What's your name?",
                "Hi! I'm your personal resume coach 😊 Let's start with the basics - what should I call you?",
                "Welcome! I'm here to help you build a standout resume. What's your full name?"
            ]
            return random.choice(greetings)
        
        elif 'email' not in collected_data:
            responses = [
                f"Awesome to meet you, {collected_data['name']}! 🌟 What's the best email to reach you at?",
                f"Great name, {collected_data['name']}! Now, what's your email address?",
                f"Nice! Hi {collected_data['name']} 👋 Could you share your email with me?"
            ]
            return random.choice(responses)
        
        elif 'phone' not in collected_data:
            responses = [
                "Perfect! 📧 And what's your phone number?",
                "Got it! Now, what's the best number to contact you?",
                "Excellent! What's your phone number? 📱"
            ]
            return random.choice(responses)
        
        elif 'location' not in collected_data:
            responses = [
                "Almost done with the basics! 🏠 Where are you located? (City, State)",
                "Great! What city and state do you call home?",
                "Perfect! Where are you based? Just need your city and state 🌍"
            ]
            return random.choice(responses)
        
        else:
            responses = [
                "Fantastic! ✨ Now let's dive into your education. Are you currently studying or have you graduated? Tell me about your degree!",
                "Perfect! 🎓 Time to talk about your academic journey. What degree are you working on or have completed?",
                "Awesome! Now for the fun part - your education! What are you studying or what did you graduate with?"
            ]
            return random.choice(responses)
    
    def _handle_education(self, collected_data: Dict, message: str) -> str:
        import random
        message_lower = message.lower()
        
        if 'degree' not in collected_data:
            degree = self._extract_degree(message)
            if degree and degree != message.strip():
                collected_data['degree'] = degree
                responses = [
                    f"Nice! {degree} sounds impressive! 🎓 Which university or college are you at?",
                    f"Cool! {degree} - that's a great field! Where are you studying?",
                    f"Awesome choice! {degree} 📚 What school are you attending?"
                ]
                return random.choice(responses)
            return "What degree are you working towards? (like Computer Science, Business, Engineering, etc.)"
        
        elif 'university' not in collected_data:
            university = message.strip()
            for phrase in ['university is', 'college is', 'i study at', 'i attend', 'studying at']:
                university = re.sub(phrase, '', university, flags=re.IGNORECASE).strip()
            collected_data['university'] = university
            responses = [
                f"Great choice! {university} 🏫 When do you graduate (or when did you graduate)?",
                f"Nice! I've heard good things about {university}! What's your graduation timeline?",
                f"{university} - excellent! When's the big graduation day? 🎉"
            ]
            return random.choice(responses)
        
        elif 'graduation_year' not in collected_data:
            year_match = re.search(r'\b20[0-9]{2}\b', message)
            if year_match:
                collected_data['graduation_year'] = year_match.group()
                responses = [
                    f"{year_match.group()} - got it! 📅 How's your GPA looking? (Only share if it's 3.5+ or just say 'skip')",
                    f"Perfect! And what's your GPA? (Feel free to skip if you'd rather not share)",
                    f"Awesome! Mind sharing your GPA? (Only if it's something you're proud of! 😊)"
                ]
                return random.choice(responses)
            else:
                collected_data['graduation_year'] = message.strip()
                return "Got it! What's your GPA? (Only share if it's 3.5 or higher, otherwise just type 'skip')"
        
        else:
            if 'skip' not in message_lower:
                gpa_match = re.search(r'\b[0-9]\.[0-9]\b', message)
                if gpa_match:
                    collected_data['gpa'] = gpa_match.group()
                    return "Impressive GPA! 🌟 Now let's talk about your work experience. Any internships, jobs, or cool work projects you've been part of?"
            responses = [
                "Perfect! 💼 Now for the exciting part - your work experience! Tell me about any internships, jobs, or work projects you've done.",
                "Great! Let's dive into your professional journey! 🚀 Any work experience, internships, or part-time jobs?",
                "Awesome! Time to showcase your experience! Tell me about your internships, jobs, or any professional work you've done."
            ]
            return random.choice(responses)
    
    def _handle_experience(self, collected_data: Dict, message: str) -> str:
        message_lower = message.lower()
        
        if 'experience' not in collected_data:
            collected_data['experience'] = []
            collected_data['exp_step'] = 'initial'
        
        # Handle no experience case
        if any(word in message_lower for word in ['no experience', 'no work', 'never worked']) and collected_data['exp_step'] == 'initial':
            return "No problem! Let's focus on your projects instead. Tell me about a significant project you've worked on - what did you build and what technologies did you use?"
        
        # Initial experience gathering
        if collected_data['exp_step'] == 'initial':
            exp_info = self._extract_experience_info(message)
            if exp_info:
                collected_data['current_exp'] = exp_info
                collected_data['exp_step'] = 'details'
                company = exp_info.get('company', 'that company')
                position = exp_info.get('position', 'that role')
                responses = [
                    f"That's awesome! 🌟 {company} as {position} - sounds like great experience! What were your main responsibilities and achievements there?",
                    f"Cool! {company} 🏢 Tell me more about what you did as {position} - any exciting projects or accomplishments?",
                    f"Nice! Working at {company} must have been interesting! What were your key contributions and learnings as {position}?"
                ]
                return random.choice(responses)
            else:
                return "Tell me about your work experience! Which company, what role, and what cool stuff did you work on? 😊"
        
        # Gathering detailed responsibilities
        elif collected_data['exp_step'] == 'details':
            if 'current_exp' in collected_data:
                collected_data['current_exp']['responsibilities'] = message.strip()
                collected_data['experience'].append(collected_data['current_exp'])
                del collected_data['current_exp']
                collected_data['exp_step'] = 'more'
                responses = [
                    "That sounds really impressive! 👏 Got any other work experience or internships to share? (or just say 'done')",
                    "Wow, great experience! Any other jobs, internships, or work projects? If not, just type 'done' 😊",
                    "Excellent work! 🚀 Any other professional experience you'd like to add? (type 'done' if that's it)"
                ]
                return random.choice(responses)
        
        # Check for more experience
        elif collected_data['exp_step'] == 'more':
            if 'done' in message_lower or 'no' in message_lower:
                responses = [
                    "Perfect! 🎯 Now let's talk about your projects! Tell me about something cool you've built - any apps, websites, or tech projects?",
                    "Awesome! Time for projects! 💻 What's something interesting you've created or worked on? Could be coding, research, anything!",
                    "Great! Let's showcase your projects! 🛠️ Tell me about a project you're proud of - what did you build and how?"
                ]
                return random.choice(responses)
            else:
                exp_info = self._extract_experience_info(message)
                if exp_info:
                    collected_data['current_exp'] = exp_info
                    collected_data['exp_step'] = 'details'
                    return f"Another great experience! Tell me about your role and achievements at {exp_info.get('company', 'that company')} 🌟"
        
        return "Tell me about your work experience: Company name, your position, and what awesome things you accomplished! 💼"
    
    def _handle_projects(self, collected_data: Dict, message: str) -> str:
        message_lower = message.lower()
        
        if 'projects' not in collected_data:
            collected_data['projects'] = []
            collected_data['proj_step'] = 'initial'
        
        # Initial project gathering
        if collected_data['proj_step'] == 'initial':
            project_info = self._extract_project_info(message)
            if project_info:
                collected_data['current_project'] = project_info
                collected_data['proj_step'] = 'details'
                project_name = project_info.get('name', 'project')
                responses = [
                    f"That sounds fascinating! 🤖 Your {project_name} - tell me more! What technologies did you use and what were the results?",
                    f"Cool project! 🔥 I'd love to hear more about your {project_name} - what tech stack and what did you achieve?",
                    f"Awesome! {project_name} sounds really interesting! 💡 What tools/languages did you use and how did it turn out?"
                ]
                return random.choice(responses)
            else:
                return "Tell me about a project you're proud of! What did you build, how did you build it, and what was the outcome? 🚀"
        
        # Gathering project details
        elif collected_data['proj_step'] == 'details':
            if 'current_project' in collected_data:
                collected_data['current_project']['details'] = message.strip()
                collected_data['projects'].append(collected_data['current_project'])
                del collected_data['current_project']
                collected_data['proj_step'] = 'more'
                responses = [
                    "That's really impressive! 🌟 Got another cool project to share? (Projects really make resumes shine! Or just say 'done')",
                    "Wow, great work! 👏 Any other projects you've worked on? They're super valuable for showcasing your skills! (or type 'done')",
                    "Excellent project! 🎯 Do you have another one to highlight? Projects are resume gold! (or just say 'done' if that's it)"
                ]
                return random.choice(responses)
        
        # Check for more projects
        elif collected_data['proj_step'] == 'more':
            if 'done' in message_lower or 'no' in message_lower:
                responses = [
                    "Perfect! 💻 Now let's talk tech skills! What programming languages are you comfortable with? (Python, Java, JavaScript, etc.)",
                    "Awesome projects! 🛠️ Time for the technical stuff - what programming languages do you know?",
                    "Great! Now for your technical arsenal! 🔧 Which programming languages are in your toolkit?"
                ]
                return random.choice(responses)
            else:
                project_info = self._extract_project_info(message)
                if project_info:
                    collected_data['current_project'] = project_info
                    collected_data['proj_step'] = 'details'
                    return f"Another great project! Tell me about your {project_info.get('name', 'project')} - the tech you used and what you accomplished! 🚀"
        
        return "Tell me about a project you've worked on - what you built, how you built it, and what awesome results you got! 💡"
    
    def _handle_skills(self, collected_data: Dict, message: str) -> str:
        message_lower = message.lower()
        
        import random
        
        if 'programming_languages' not in collected_data:
            skills = self._extract_skills(message, ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'html', 'css', 'sql'])
            if skills:
                collected_data['programming_languages'] = skills
                skill_list = ', '.join(skills)
                responses = [
                    f"Nice skill set! {skill_list} 💪 What about frameworks and libraries? (React, Django, TensorFlow, etc.)",
                    f"Great languages! {skill_list} 🔥 Which frameworks or libraries do you work with?",
                    f"Solid foundation! {skill_list} ⚡ Any frameworks, libraries, or tools you use regularly?"
                ]
                return random.choice(responses)
            else:
                return "What programming languages are you comfortable with? (Python, Java, JavaScript, C++, etc.) 💻"
        
        elif 'frameworks' not in collected_data:
            frameworks = self._extract_skills(message, ['react', 'django', 'flask', 'spring', 'tensorflow', 'pytorch', 'angular', 'vue', 'express'])
            collected_data['frameworks'] = frameworks
            if frameworks:
                fw_list = ', '.join(frameworks)
                responses = [
                    f"Awesome! {fw_list} 🚀 What about databases and development tools? (MySQL, Git, Docker, AWS, etc.)",
                    f"Great choices! {fw_list} 🛠️ Which databases and tools do you use?",
                    f"Nice! {fw_list} ⚡ Any databases, cloud platforms, or dev tools in your arsenal?"
                ]
                return random.choice(responses)
            else:
                return "Cool! What about databases and development tools? (MySQL, MongoDB, Git, Docker, AWS, etc.) 🛠️"
        
        elif 'tools' not in collected_data:
            tools = self._extract_skills(message, ['git', 'docker', 'mysql', 'mongodb', 'aws', 'linux', 'kubernetes', 'jenkins'])
            collected_data['tools'] = tools
            responses = [
                "Perfect! 🎯 Last question - any certifications, awards, or special achievements you'd like to highlight? (or just say 'done')",
                "Excellent tech stack! 🌟 Got any certifications, achievements, or cool accomplishments to add? (type 'done' if not)",
                "Great tools! 💡 Any certifications, awards, or special skills worth mentioning? (or just type 'done')"
            ]
            return random.choice(responses)
        
        else:
            if 'done' not in message_lower:
                collected_data['additional'] = message.strip()
                return "🎉 AMAZING! Your resume is absolutely complete and looking fantastic! ✨\n\n🌟 Here's what we've built together:\n\n✅ Personal Information\n✅ Education Details  \n✅ Work Experience\n✅ Impressive Projects\n✅ Technical Skills\n✅ Additional Achievements\n\n🚀 Your professional resume is ready to help you land that dream job! You can download it as PDF now! 📄"
            else:
                responses = [
                    "🎉 WOW! Your resume is absolutely stellar! ⭐\n\n🌟 We've created something amazing together:\n\n✅ Personal Info\n✅ Education\n✅ Experience\n✅ Projects\n✅ Skills\n\n🚀 Ready to impress employers? Download your professional resume now! 📄",
                    "🎊 Fantastic! Your resume is complete and looking incredible! 💫\n\n🏆 What we've accomplished:\n\n✅ Contact Details\n✅ Academic Background\n✅ Professional Experience\n✅ Amazing Projects\n✅ Technical Expertise\n\n🎯 Time to land that dream job! Your resume is ready for download! 📋"
                ]
                return random.choice(responses)
    
    def _handle_completion(self, collected_data: Dict) -> str:
        return "Your resume is complete! You can download it as PDF or continue chatting if you need to make any changes."
    
    def _move_to_next_section(self, session_data: Dict, next_section: str):
        """Move to the next section of resume building"""
        session_data['current_section'] = next_section
    
    def _extract_degree(self, message: str) -> str:
        """Extract degree information from message"""
        message_lower = message.lower()
        
        # Common degree patterns
        degree_patterns = {
            r'(computer science|cs)': 'Bachelor of Science in Computer Science',
            r'(software engineering|software eng)': 'Bachelor of Science in Software Engineering',
            r'(electrical engineering|ee)': 'Bachelor of Science in Electrical Engineering',
            r'(mechanical engineering|me)': 'Bachelor of Science in Mechanical Engineering',
            r'(business|bba|business administration)': 'Bachelor of Business Administration',
            r'(data science|ds)': 'Bachelor of Science in Data Science',
            r'(information technology|it)': 'Bachelor of Science in Information Technology',
            r'(master|mba|ms|ma)': 'Master\'s Degree',
            r'(bachelor|bs|ba|btech|bsc)': 'Bachelor\'s Degree'
        }
        
        for pattern, degree in degree_patterns.items():
            if re.search(pattern, message_lower):
                return degree
        
        # If no pattern matches, return cleaned message
        clean_msg = message.strip()
        for phrase in ['my degree is', 'i am studying', 'pursuing', 'degree in']:
            clean_msg = re.sub(phrase, '', clean_msg, flags=re.IGNORECASE).strip()
        
        return clean_msg if clean_msg else message.strip()
    
    def _auto_correct_message(self, message: str) -> str:
        """Auto-correct common typos and normalize input"""
        corrections = {
            'teh': 'the', 'adn': 'and', 'hte': 'the', 'taht': 'that',
            'universtiy': 'university', 'univeristy': 'university', 'unversity': 'university',
            'collge': 'college', 'scince': 'science', 'enginerring': 'engineering',
            'compter': 'computer', 'computr': 'computer', 'comuter': 'computer',
            'pythno': 'python', 'pythn': 'python', 'phyton': 'python',
            'javasript': 'javascript', 'javascrpit': 'javascript',
            'internshp': 'internship', 'intership': 'internship',
            'compny': 'company', 'experince': 'experience',
            'dont': "don't", 'cant': "can't", 'im': "I'm", 'ive': "I've",
            'doen': 'done', 'don': 'done', 'skipt': 'skip'
        }
        
        words = message.lower().split()
        corrected_words = []
        
        for word in words:
            clean_word = re.sub(r'[^a-zA-Z0-9]', '', word)
            if clean_word in corrections:
                corrected_words.append(corrections[clean_word])
            else:
                best_match = self._find_closest_match(clean_word, corrections.keys())
                corrected_words.append(corrections[best_match] if best_match else word)
        
        return ' '.join(corrected_words).strip()
    
    def _find_closest_match(self, word: str, candidates: List[str], threshold: float = 0.8) -> Optional[str]:
        """Find closest matching word using fuzzy matching"""
        if len(word) < 3:
            return None
        
        best_match = None
        best_ratio = 0
        
        for candidate in candidates:
            if abs(len(word) - len(candidate)) <= 2:
                ratio = SequenceMatcher(None, word, candidate).ratio()
                if ratio > best_ratio and ratio >= threshold:
                    best_ratio = ratio
                    best_match = candidate
        
        return best_match
    
    def _extract_skills(self, message: str, skill_list: List[str]) -> List[str]:
        """Extract skills from message based on known skill list"""
        message_lower = message.lower()
        found_skills = []
        for skill in skill_list:
            if skill in message_lower:
                found_skills.append(skill.title())
        
        # Also extract any capitalized words that might be technologies
        words = message.split()
        for word in words:
            if word[0].isupper() and len(word) > 2:
                found_skills.append(word)
        
        return found_skills
    
    def _extract_experience_info(self, message: str) -> Dict:
        """Extract work experience information from message"""
        info = {}
        
        # Extract company names (look for common patterns)
        companies = re.findall(r'\b[A-Z][a-zA-Z\s&]+(?:Inc|LLC|Corp|Company|Technologies|Tech|AI|Solutions|Systems)?\b', message)
        if companies:
            info['company'] = companies[0].strip()
        
        # Extract position/role
        positions = ['intern', 'developer', 'engineer', 'analyst', 'manager', 'assistant', 'associate']
        for pos in positions:
            if pos in message.lower():
                info['position'] = pos.title()
                break
        
        # Extract duration/dates
        date_patterns = [r'\b\w+ \d{4}\s*-\s*\w+ \d{4}\b', r'\d{1,2}/\d{4}\s*-\s*\d{1,2}/\d{4}', r'\w+ \d{4} - \w+ \d{4}']
        for pattern in date_patterns:
            match = re.search(pattern, message)
            if match:
                info['duration'] = match.group()
                break
        
        return info if info else None
    
    def _extract_project_info(self, message: str) -> Dict:
        """Extract project information from message"""
        info = {}
        
        # Look for project names or types
        project_keywords = ['detection', 'classifier', 'app', 'website', 'system', 'platform', 'tool', 'bot', 'game']
        for keyword in project_keywords:
            if keyword in message.lower():
                # Try to extract the full project name
                words = message.split()
                for i, word in enumerate(words):
                    if keyword in word.lower():
                        # Take surrounding words as project name
                        start = max(0, i-2)
                        end = min(len(words), i+3)
                        info['name'] = ' '.join(words[start:end]).strip()
                        break
                break
        
        # Extract technologies mentioned
        tech_keywords = ['python', 'java', 'react', 'tensorflow', 'opencv', 'ml', 'ai', 'web', 'mobile']
        technologies = []
        for tech in tech_keywords:
            if tech in message.lower():
                technologies.append(tech.title())
        
        if technologies:
            info['technologies'] = technologies
        
        return info if info else {'name': 'Project', 'technologies': []}
    
    def get_resume_summary(self, collected_data: Dict) -> str:
        """Generate a summary of collected resume data"""
        summary = "Here's what we've collected for your resume:\n\n"
        
        if 'name' in collected_data:
            summary += f"👤 Name: {collected_data['name']}\n"
        if 'email' in collected_data:
            summary += f"📧 Email: {collected_data['email']}\n"
        if 'phone' in collected_data:
            summary += f"📱 Phone: {collected_data['phone']}\n"
        if 'location' in collected_data:
            summary += f"📍 Location: {collected_data['location']}\n"
        
        summary += "\n🎓 Education:\n"
        if 'degree' in collected_data:
            summary += f"  • {collected_data['degree']}\n"
        if 'university' in collected_data:
            summary += f"  • {collected_data['university']}\n"
        
        if 'experience' in collected_data and collected_data['experience']:
            summary += "\n💼 Experience:\n"
            for exp in collected_data['experience']:
                summary += f"  • {exp.get('position', 'Position')} at {exp.get('company', 'Company')}\n"
        
        if 'projects' in collected_data and collected_data['projects']:
            summary += "\n🚀 Projects:\n"
            for proj in collected_data['projects']:
                summary += f"  • {proj.get('name', 'Project')}\n"
        
        if 'programming_languages' in collected_data:
            summary += f"\n💻 Skills: {', '.join(collected_data['programming_languages'])}\n"
        
        summary += "\nYour resume is ready to download!"
        return summary
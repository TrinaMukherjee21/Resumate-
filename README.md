# Resumate - Advanced Conversational Resume Builder

A conversational AI system with extended features for professional resume generation.

## Core Features

- **Conversational Interface**: Natural chat with voice input/output
- **AI Extraction**: OpenAI-powered entity extraction and summarization
- **MongoDB Storage**: Persistent session and resume data
- **PDF Export**: Download resumes and cover letters as PDF

## Extended Features

- **🎤 Voice Input**: Speech-to-text for hands-free interaction
- **🔊 Voice Synthesis**: Text-to-speech for bot responses
- **🎯 Job Targeting**: Tailor resume for specific job descriptions
- **📝 Cover Letters**: Generate matching cover letters
- **🎓 Interview Prep**: Get relevant interview questions
- **🏷️ Skill Normalization**: Standardize skills using industry taxonomy
- **🔒 Privacy Protection**: PII anonymization and encryption

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Setup MongoDB & Environment**
   ```bash
   cp .env.example .env
   # Add OpenAI API key and MongoDB URL
   ```

3. **Run Application**
   ```bash
   python main.py
   ```

4. **Open Browser**
   Navigate to `http://localhost:8000`

## Extended API Endpoints

- `POST /api/tailor/{session_id}` - Tailor resume for job
- `GET /api/cover-letter/{session_id}/download` - Generate cover letter
- `GET /api/interview-prep/{session_id}` - Get interview questions
- `POST /api/normalize-skills/{session_id}` - Normalize skills

## Usage Flow

1. **Voice/Text Chat**: Describe your background using voice or text
2. **AI Extraction**: System extracts structured resume data
3. **Job Targeting**: Paste job description to tailor resume
4. **Multi-Format Export**: Download resume, cover letter, interview prep
5. **Privacy Protection**: All PII is encrypted and can be anonymized

## Privacy Features

- Local data encryption for sensitive information
- PII anonymization for demo/sharing purposes
- Session-based storage with automatic cleanup
- No data retention beyond session lifecycle
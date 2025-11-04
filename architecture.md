# Resumate System Architecture

## High-Level Components

### Frontend Layer
- **Conversational UI**: HTML/CSS/JavaScript with voice input/output
- **Resume Preview Editor**: Real-time preview with editing capabilities
- **Voice Integration**: Web Speech API for speech-to-text and text-to-speech

### API Layer (FastAPI)
- **Session Endpoints** (`/api/session_endpoints.py`): Chat, extraction, session management
- **Export Endpoints** (`/api/export_endpoints.py`): PDF/DOCX generation and download
- **Extended Features**: Job targeting, cover letters, interview prep
- **Authentication**: JWT-based auth with OAuth support

### Service Layer
- **LLM Service** (`services/llm_service.py`): Abstraction for OpenAI/Llama/Mistral
- **NER Service** (`services/ner_service.py`): spaCy + rule-based entity extraction
- **Export Service** (`services/export_service.py`): WeasyPrint (PDF) + python-docx (DOCX)
- **Auth Service** (`services/auth_service.py`): JWT tokens + bcrypt password hashing

### Data Layer
- **MongoDB**: Session storage, conversation history, extracted resume data
- **Encrypted Storage**: PII encryption and anonymization
- **Collections**: `sessions`, `users`, `resumes`

## Data Flow

1. **Session Start**: User initiates conversation (text/voice)
2. **Real-time NER**: Extract entities as conversation progresses
3. **Conversation Logging**: Store messages and entities in MongoDB
4. **LLM Processing**: Generate responses and structure data
5. **Preview Generation**: Real-time HTML preview with editing
6. **Export Pipeline**: Generate PDF/DOCX with professional formatting
7. **Extended Features**: Job targeting, cover letters, interview prep

## Security & Privacy

- **Encryption**: All PII encrypted at rest using Fernet
- **Anonymization**: Hash-based PII replacement for demos
- **Authentication**: JWT tokens with secure password hashing
- **Session Management**: Automatic cleanup and data retention policies

## Scalability Considerations

- **Service Abstraction**: Easy switching between LLM providers
- **Async Operations**: Non-blocking database and API calls
- **Modular Architecture**: Independent service components
- **Caching**: Session and entity caching for performance
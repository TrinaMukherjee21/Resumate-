import openai
import json
from typing import Dict, List, Optional
from abc import ABC, abstractmethod

class LLMService(ABC):
    @abstractmethod
    def chat_completion(self, messages: List[Dict], temperature: float = 0.7) -> str:
        pass

class OpenAIService(LLMService):
    def __init__(self, api_key: str):
        openai.api_key = api_key
        self.assistant = None
        self.session_data = {}
    
    def chat_completion(self, messages: List[Dict], temperature: float = 0.7) -> str:
        # Always use demo mode for now since API has quota issues
        return self._demo_response(messages)
        
        # Original API code (disabled for demo)
        # if not openai.api_key or openai.api_key == "sk-test-key-placeholder":
        #     return self._demo_response(messages)
        # 
        # try:
        #     response = openai.ChatCompletion.create(
        #         model="gpt-3.5-turbo",
        #         messages=messages,
        #         temperature=temperature
        #     )
        #     return response.choices[0].message.content.strip()
        # except openai.error.RateLimitError:
        #     return self._demo_response(messages)
        # except Exception as e:
        #     return self._demo_response(messages)
    
    def _demo_response(self, messages: List[Dict]) -> str:
        from services.resume_assistant import ResumeAssistant
        
        # Initialize assistant if not exists
        if self.assistant is None:
            self.assistant = ResumeAssistant()
        
        user_msg = messages[-1]['content'] if messages else ""
        
        # Get intelligent response from resume assistant
        return self.assistant.get_next_question(self.session_data, user_msg)
    
    def load_session_data(self, session_data: Dict):
        """Load session data from database"""
        self.session_data = session_data
    
    def get_session_data(self) -> Dict:
        """Get current session data"""
        return self.session_data

class LlamaService(LLMService):
    def __init__(self, endpoint: str):
        self.endpoint = endpoint
    
    def chat_completion(self, messages: List[Dict], temperature: float = 0.7) -> str:
        # Placeholder for Llama/Mistral inference
        # Would integrate with local inference server or API
        return "Llama response placeholder"
import hashlib
import json
from cryptography.fernet import Fernet
from typing import Dict, Any

class PrivacyManager:
    def __init__(self):
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
    
    def anonymize_pii(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Replace PII with hashed versions for privacy"""
        anonymized = data.copy()
        
        if 'email' in anonymized and anonymized['email']:
            anonymized['email'] = self._hash_email(anonymized['email'])
        
        if 'phone' in anonymized and anonymized['phone']:
            anonymized['phone'] = self._hash_phone(anonymized['phone'])
        
        if 'name' in anonymized and anonymized['name']:
            anonymized['name'] = self._hash_name(anonymized['name'])
            
        return anonymized
    
    def _hash_email(self, email: str) -> str:
        domain = email.split('@')[-1] if '@' in email else 'example.com'
        return f"user_{hashlib.md5(email.encode()).hexdigest()[:8]}@{domain}"
    
    def _hash_phone(self, phone: str) -> str:
        return f"({hashlib.md5(phone.encode()).hexdigest()[:3]}) XXX-XXXX"
    
    def _hash_name(self, name: str) -> str:
        parts = name.split()
        if len(parts) >= 2:
            return f"{parts[0][0]}. {hashlib.md5(name.encode()).hexdigest()[:8].title()}"
        return hashlib.md5(name.encode()).hexdigest()[:8].title()
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data for storage"""
        return self.cipher.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt data for processing"""
        return self.cipher.decrypt(encrypted_data.encode()).decode()
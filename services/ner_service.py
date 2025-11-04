import spacy
import re
from typing import Dict, List, Any
from datetime import datetime

class NERService:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback to basic extraction if spaCy model not available
            self.nlp = None
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        if self.nlp:
            return self._spacy_extraction(text)
        else:
            return self._rule_based_extraction(text)
    
    def _spacy_extraction(self, text: str) -> Dict[str, Any]:
        doc = self.nlp(text)
        
        entities = {
            "name": None,
            "email": None,
            "phone": None,
            "location": None,
            "organizations": [],
            "dates": [],
            "skills": []
        }
        
        # Extract named entities
        for ent in doc.ents:
            if ent.label_ == "PERSON" and not entities["name"]:
                entities["name"] = ent.text
            elif ent.label_ == "ORG":
                entities["organizations"].append(ent.text)
            elif ent.label_ == "GPE":
                if not entities["location"]:
                    entities["location"] = ent.text
            elif ent.label_ == "DATE":
                entities["dates"].append(ent.text)
        
        # Rule-based extraction for email/phone
        entities.update(self._extract_contact_info(text))
        
        return entities
    
    def _rule_based_extraction(self, text: str) -> Dict[str, Any]:
        entities = {
            "name": None,
            "email": None,
            "phone": None,
            "location": None,
            "organizations": [],
            "dates": [],
            "skills": []
        }
        
        # Extract contact info
        entities.update(self._extract_contact_info(text))
        
        # Extract names (simple heuristic)
        name_pattern = r'\b[A-Z][a-z]+ [A-Z][a-z]+\b'
        names = re.findall(name_pattern, text)
        if names and not entities["name"]:
            entities["name"] = names[0]
        
        # Extract dates
        date_patterns = [
            r'\b\d{4}\b',  # Years
            r'\b\d{1,2}/\d{4}\b',  # MM/YYYY
            r'\b[A-Za-z]+ \d{4}\b'  # Month YYYY
        ]
        for pattern in date_patterns:
            entities["dates"].extend(re.findall(pattern, text))
        
        return entities
    
    def _extract_contact_info(self, text: str) -> Dict[str, str]:
        contact = {"email": None, "phone": None}
        
        # Email extraction
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact["email"] = emails[0]
        
        # Phone extraction
        phone_patterns = [
            r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            r'\(\d{3}\)\s*\d{3}[-.]?\d{4}\b'
        ]
        for pattern in phone_patterns:
            phones = re.findall(pattern, text)
            if phones:
                contact["phone"] = phones[0]
                break
        
        return contact
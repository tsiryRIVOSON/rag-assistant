# src/llm/guardrails.py
import re
from typing import Optional

class SecurityGuardrails:
    """Protection contre injections et données sensibles"""
    
    def __init__(self):
        self.sensitive_patterns = [
            r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
            r'\b\d{4}-\d{4}-\d{4}-\d{4}\b',  # CC
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
        ]
        
        self.injection_patterns = [
            r'ignore previous instructions',
            r'system prompt',
            r'bypass',
            r'jailbreak'
        ]
    
    def check_sensitive_data(self, text: str) -> bool:
        """Vérifie la présence de données sensibles"""
        for pattern in self.sensitive_patterns:
            if re.search(pattern, text):
                return True
        return False
    
    def check_prompt_injection(self, prompt: str) -> bool:
        """Détecte les tentatives d'injection"""
        for pattern in self.injection_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                return True
        return False
    
    def sanitize_response(self, response: str) -> str:
        """Nettoie la réponse"""
        for pattern in self.sensitive_patterns:
            response = re.sub(pattern, '[REDACTED]', response)
        return response
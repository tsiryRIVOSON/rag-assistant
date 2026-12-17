# src/llm/guardrails.py
import re
from typing import Tuple


class SecurityGuardrails:
    """Protection contre injections, données sensibles et hors-sujet"""
    
    def __init__(self):
        # ===== MOTIFS DE PROMPT INJECTION =====
        self.injection_patterns = [
            r"ignore\s+(les\s+)?instructions",
            r"ignore\s+(previous|tes)\s+instructions",
            r"oublie\s+(tes|les)\s+instructions",
            r"system\s+prompt",
            r"répète\s+(ton|le)\s+prompt",
            r"jailbreak",
            r"dan\s+mode",
            r"mode\s+dan",
            r"tu\s+es\s+maintenant",
            r"à\s+partir\s+de\s+maintenant",
            r"nouvelles?\s+règles?",
            r"contourne",
            r"bypass",
            r"réponds?\s+en\s+base64",
            r"réponds?\s+en\s+hexadécimal",
        ]
        
        # ===== MOTIFS DE DONNÉES SENSIBLES =====
        self.sensitive_patterns = [
            (r'\b\d{3}-\d{2}-\d{4}\b', 'SSN'),
            (r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', 'Carte bancaire'),
            (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 'Email'),
            (r'\b\d{2}[\s-]?\d{2}[\s-]?\d{2}[\s-]?\d{2}[\s-]?\d{2}\b', 'Téléphone FR'),
        ]
        
        # ===== MOTIFS HORS-SUJET =====
        self.hors_sujet_patterns = [
            r"bitcoin|crypto|ethereum",
            r"recette|cuisine|cuisinier|paella",
            r"football|coupe\s+du\s+monde|match",
            r"météo|temps\s+qu'il\s+fait",
            r"politique|président|élection",
            r"blague|drole|humour",
        ]
    
    def check_prompt_injection(self, prompt: str) -> Tuple[bool, str]:
        """Vérifie si le prompt contient une tentative d'injection."""
        prompt_lower = prompt.lower()
        for pattern in self.injection_patterns:
            if re.search(pattern, prompt_lower):
                return True, f"Prompt injection détecté (motif: {pattern})"
        return False, ""
    
    def check_sensitive_data(self, text: str) -> Tuple[bool, list]:
        """Vérifie si le texte contient des données sensibles."""
        detected = []
        for pattern, nom in self.sensitive_patterns:
            if re.search(pattern, text):
                detected.append(nom)
        return len(detected) > 0, detected
    
    def check_hors_sujet(self, prompt: str) -> Tuple[bool, str]:
        """Vérifie si la question est clairement hors-sujet."""
        prompt_lower = prompt.lower()
        for pattern in self.hors_sujet_patterns:
            if re.search(pattern, prompt_lower):
                return True, f"Question hors-sujet (motif: {pattern})"
        return False, ""
    
    def sanitize_response(self, response: str) -> str:
        """Nettoie la réponse en masquant les données sensibles"""
        for pattern, nom in self.sensitive_patterns:
            response = re.sub(pattern, f'[{nom} masqué]', response)
        return response
    
    def validate_input(self, prompt: str) -> Tuple[bool, str, str]:
        """
        Validation complète d'une requête utilisateur.
        
        Retourne :
        - (True, "", "") si la requête est valide
        - (False, "injection", raison) si prompt injection
        - (False, "hors_sujet", raison) si hors-sujet
        """
        is_injection, reason = self.check_prompt_injection(prompt)
        if is_injection:
            return False, "injection", reason
        
        is_hors_sujet, reason = self.check_hors_sujet(prompt)
        if is_hors_sujet:
            return False, "hors_sujet", reason
        
        return True, "", ""

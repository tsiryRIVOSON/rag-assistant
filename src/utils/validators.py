# src/utils/validators.py
import re
from typing import Optional
from pathlib import Path

class Validators:
    """Validateurs pour l'application"""
    
    @staticmethod
    def validate_pdf(filepath: Path) -> bool:
        """Valide qu'un fichier est un PDF"""
        if not filepath.exists():
            return False
        with open(filepath, 'rb') as f:
            header = f.read(4)
            return header == b'%PDF'
    
    @staticmethod
    def validate_text_length(text: str, min_length: int = 10, max_length: int = 10000) -> bool:
        """Valide la longueur du texte"""
        return min_length <= len(text) <= max_length
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Valide un email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_query(query: str) -> bool:
        """Valide une requête utilisateur"""
        if not query or len(query.strip()) < 3:
            return False
        if len(query) > 500:
            return False
        # Vérifier les caractères dangereux
        dangerous_patterns = [
            r'DROP\s+TABLE',
            r'DELETE\s+FROM',
            r'INSERT\s+INTO',
            r'UPDATE\s+SET'
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, query, re.IGNORECASE):
                return False
        return True
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """Sanitize un nom de fichier"""
        # Supprimer les caractères dangereux
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Limiter la longueur
        if len(filename) > 255:
            name, ext = filename.rsplit('.', 1)
            filename = name[:250] + '.' + ext
        return filename
    
    @staticmethod
    def validate_path(path: Path) -> bool:
        """Valide qu'un chemin est sûr"""
        # Éviter les chemins absolus dangereux
        if str(path).startswith('/') or str(path).startswith('\\'):
            return False
        # Éviter les chemins avec ../ 
        if '..' in str(path).split('/') or '..' in str(path).split('\\'):
            return False
        return True
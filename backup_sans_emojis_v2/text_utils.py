# src/utils/text_utils.py
import re
from typing import List, Optional
import unicodedata

class TextUtils:
    """Utilitaires pour le traitement de texte"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """Nettoie le texte"""
        # Supprimer les caractères spéciaux
        text = re.sub(r'[^\w\s\.\,\!\?\-\:\;]', ' ', text)
        # Normaliser les espaces
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """Normalise le texte (supprime accents, etc.)"""
        text = unicodedata.normalize('NFKD', text)
        text = text.encode('ascii', 'ignore').decode('ascii')
        return text
    
    @staticmethod
    def extract_keywords(text: str, n: int = 10) -> List[str]:
        """Extrait les mots-clés du texte"""
        from sklearn.feature_extraction.text import CountVectorizer
        
        # Tokenization
        vectorizer = CountVectorizer(stop_words='english', max_features=n)
        matrix = vectorizer.fit_transform([text])
        features = vectorizer.get_feature_names_out()
        
        # Récupérer les mots les plus fréquents
        word_counts = matrix.toarray()[0]
        top_indices = word_counts.argsort()[-n:][::-1]
        
        return [features[i] for i in top_indices]
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
        """Tronque le texte à une longueur maximale"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def extract_sentences(text: str) -> List[str]:
        """Extrait les phrases du texte"""
        import nltk
        from nltk.tokenize import sent_tokenize
        
        nltk.download('punkt', quiet=True)
        return sent_tokenize(text)
    
    @staticmethod
    def similarity_score(text1: str, text2: str) -> float:
        """Calcule la similarité entre deux textes"""
        from difflib import SequenceMatcher
        
        return SequenceMatcher(None, text1, text2).ratio()
# src/llm/memory.py
from typing import List, Dict
import json
import os


class ConversationMemory:
    """
    Gestion de l'historique conversationnel pour permettre les questions de suivi.
    """
    
    def __init__(self, max_messages: int = 10, persist_file: str = None):
        """
        Args:
            max_messages: Nombre max de messages à conserver (fenêtre glissante)
            persist_file: Fichier de persistance (optionnel)
        """
        self.max_messages = max_messages
        self.persist_file = persist_file
        self.messages: List[Dict] = []
        
        # Charger l'historique si un fichier existe
        if persist_file and os.path.exists(persist_file):
            self.load()
    
    def add_user_message(self, content: str):
        """Ajoute un message utilisateur"""
        self.messages.append({"role": "user", "content": content})
        self._trim()
        self._save()
    
    def add_assistant_message(self, content: str, sources: List[Dict] = None):
        """Ajoute un message assistant (avec sources optionnelles)"""
        self.messages.append({
            "role": "assistant",
            "content": content,
            "sources": sources or []
        })
        self._trim()
        self._save()
    
    def get_history(self, last_n: int = None) -> List[Dict]:
        """Retourne l'historique (complet ou les N derniers messages)"""
        if last_n is None:
            return self.messages.copy()
        return self.messages[-last_n:]
    
    def get_context_for_llm(self, last_n: int = 6) -> str:
        """
        Formate l'historique pour le LLM (sous forme de texte).
        Utilisé pour les questions de suivi.
        """
        history = self.get_history(last_n)
        if not history:
            return ""
        
        context = "Historique de la conversation :\n\n"
        for msg in history:
            role = "Utilisateur" if msg["role"] == "user" else "Assistant"
            context += f"{role} : {msg['content']}\n\n"
        
        return context
    
    def clear(self):
        """Efface l'historique"""
        self.messages = []
        self._save()
    
    def _trim(self):
        """Garde seulement les max_messages derniers"""
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
    
    def _save(self):
        """Sauvegarde dans un fichier JSON"""
        if self.persist_file:
            with open(self.persist_file, "w", encoding="utf-8") as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=2)
    
    def load(self):
        """Charge depuis le fichier JSON"""
        try:
            with open(self.persist_file, "r", encoding="utf-8") as f:
                self.messages = json.load(f)
        except Exception as e:
            print(f"[WARN] Impossible de charger la memoire : {e}")
            self.messages = []

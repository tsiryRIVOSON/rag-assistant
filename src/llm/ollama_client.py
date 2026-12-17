# src/llm/ollama_client.py
import subprocess
import platform
from pathlib import Path
from urllib import response
import ollama
import logging
import requests

logger = logging.getLogger(__name__)

class OllamaClient:
    """Client pour Ollama - LLM local"""
    
    def __init__(self, model_name: str = "phi3", host: str = "http://localhost:11434"):
        # IL FAUT DÉFINIR model_name AVANT de l'utiliser
        self.model_name = model_name
        # Forcer le préfixe http:// si absent
        if not host.startswith("http"):
            host = f"http://{host}"
        self.host = host
        self.client = ollama.Client(host=host)

        # ❌ À SUPPRIMER :
        # subprocess.run(["ollama", "--version"])
        # subprocess.run(["ollama", "list"])

        # Vérification HTTP avec timeout (remplace les CLI sans timeout)
        # ✅ Remplacer par un appel HTTP avec timeout
        try:
            requests.get(f"{host}/api/tags", timeout=5)
        except requests.exceptions.RequestException:
            raise ConnectionError(
                f"Ollama ne répond pas sur {host}. "
                "Lance 'ollama serve' dans un terminal."
            )
        
        # Vérifier uniquement si Ollama est installé (sans télécharger)
        self._ensure_ollama_installed()
    
    def _ensure_ollama_installed(self):
        """Vérifie si Ollama est installé (sans télécharger)"""
        if not self._is_ollama_installed():
            print("Ollama n'est pas installé. Installez-le depuis https://ollama.com")
            return
        
        # Vérifier si le modèle est disponible (sans télécharger)
        self._check_model_available()
    
    def _is_ollama_installed(self) -> bool:
        """Vérifie si Ollama est installé"""
        try:
            subprocess.run(["ollama", "--version"], 
                         capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _check_model_available(self):
        """Vérifie si le modèle est disponible sans télécharger"""
        try:
            result = subprocess.run(
                ["ollama", "list"],
                capture_output=True, text=True
            )
            if self.model_name in result.stdout:
                print(f"Modèle {self.model_name} disponible")
            else:
                print(f"Modèle {self.model_name} non trouvé. Utilisez 'ollama pull {self.model_name}' pour le télécharger.")
        except Exception as e:
            print(f"Erreur vérification modèle: {e}")
    
    def generate(self, prompt: str, context: list, template: dict, temperature: float = 0.7, num_predict: int = 256) -> str:
        """Génère une réponse avec contexte (optimisé)"""
        formatted_prompt = self._format_prompt(prompt, context, template)
        
        response = self.client.generate(
            model=self.model_name,
            prompt=formatted_prompt,
            keep_alive="30m", # ← garde le modèle 30 min en RAM
            options={
                "temperature": temperature,
                "top_p": 0.9,
                "num_predict": num_predict,
                "num_ctx": 2048,
                "stop": ["\n\nQuestion:", "\n\nQuestion :", "\n\nQ:", "\n\nQuestion: "]
            }
        )
        
        return response['response']
    
    def _format_prompt(self, prompt: str, context: list, template: dict) -> str:
        """Formate le prompt avec contexte"""
        context_text = "\n\n".join(context)
        
        return f"""
{template['system']}

Contexte:
{context_text}

Question: {prompt}

Réponse:
"""
    
    def change_model(self, new_model: str):
        """Change le modèle LLM sans redémarrer"""
        self.model_name = new_model
    
    def list_models(self) -> list:
        """Liste les modèles disponibles"""
        models = self.client.list()
        return [model['name'] for model in models]

    def generate_stream(self, prompt: str, context: list, template: dict, temperature: float = 0.7):
        """Génère la réponse en streaming (mot par mot)."""
        formatted_prompt = self._format_prompt(prompt, context, template)
        
        # Appel avec stream=True
        response = self.client.generate(
            model=self.model_name,
            prompt=formatted_prompt,
            stream=True,
            options={
                "temperature": temperature,
                "num_predict": 256,
                "num_ctx": 2048,
                "stop": ["\n\nQuestion:", "\n\nQ:"]
            }
        )
        
        for chunk in response:
            if 'response' in chunk:
                yield chunk['response']
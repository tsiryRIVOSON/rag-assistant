# src/config/settings.py
import os
from pathlib import Path
from dotenv import load_dotenv
import yaml

# Charger les variables d'environnement
load_dotenv()

class Config:
    """Configuration centralisée de l'application"""
    
    # Chemins de base
    BASE_DIR = Path(__file__).parent.parent.parent
    DATA_DIR = BASE_DIR / "data"
    LOG_DIR = DATA_DIR / "logs"
    CACHE_DIR = DATA_DIR / "cache"
    
    # Configuration LLM
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "localhost")
    OLLAMA_PORT = os.getenv("OLLAMA_PORT", "11434")
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3")
    
    # Configuration Vector Store
    VECTOR_STORE_TYPE = os.getenv("VECTOR_STORE_TYPE", "chroma")
    VECTOR_STORE_PATH = DATA_DIR / "vector_store"
    
    # Configuration Embeddings
    # [OK] On aligne le nom du modèle et la dimension
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    EMBEDDING_DIMENSION = 384  # [OK] Changé de 768 à 384 pour correspondre à all-MiniLM-L6-v2

    # Configuration RAG
    # [OK] On aligne avec ce qu'on utilise réellement dans le code (512 au lieu de 1000)
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 512)) 
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 50))
    TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", 5))
    HYBRID_WEIGHT_DENSE = float(os.getenv("HYBRID_WEIGHT_DENSE", 0.7))
    
    # Configuration Performance
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", 4))
    CACHE_TTL = int(os.getenv("CACHE_TTL", 3600))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
    
    # Configuration Sécurité
    ENABLE_GUARDRAILS = os.getenv("ENABLE_GUARDRAILS", "true").lower() == "true"
    SENSITIVE_PATTERNS = [
        r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        r'\b\d{4}-\d{4}-\d{4}-\d{4}\b',  # CC
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'  # Email
    ]
    
    # Configuration Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_RETENTION_DAYS = int(os.getenv("LOG_RETENTION_DAYS", 30))
    
    @classmethod
    def load_yaml_config(cls, env: str = "development"):
        """Charge la configuration depuis un fichier YAML"""
        config_file = cls.BASE_DIR / "config" / f"{env}.yaml"
        if config_file.exists():
            with open(config_file, 'r') as f:
                yaml_config = yaml.safe_load(f)
                for key, value in yaml_config.items():
                    setattr(cls, key.upper(), value)
    
    @classmethod
    def get_model_config(cls, model_name: str = None) -> dict:
        """Récupère la configuration d'un modèle"""
        model_name = model_name or cls.DEFAULT_MODEL
        config_file = cls.BASE_DIR / "src" / "config" / "model_config.yaml"
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                models = yaml.safe_load(f)
                return models.get(model_name, {})
        return {}

# Initialisation
Config.load_yaml_config(os.getenv("ENVIRONMENT", "development"))
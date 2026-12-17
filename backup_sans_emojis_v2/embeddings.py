# src/core/embeddings.py
import os
import logging
import hashlib
import numpy as np
from typing import List

# Désactiver les téléchargements et vérifications en ligne
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    """Génération d'embeddings locale avec cache et mode hors ligne"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        # Dossier de cache
        self.cache_dir = "./data/embeddings_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
        logger.info(f"[DOSSIER] Cache embeddings: {self.cache_dir}")
        
        # src/core/embeddings.py (Version finale stricte et 100% locale)

        try:
            from sentence_transformers import SentenceTransformer
            
            # On force le mode local strict (pas de connexion HF)
            self.model = SentenceTransformer(
                model_name,
                cache_folder=self.cache_dir,
                local_files_only=True 
            )
            logger.info(f"[OK] Modèle embeddings chargé depuis le cache local: {model_name}")
            
        except ImportError:
            logger.error("[ERREUR] sentence-transformers non installé")
            raise
        except Exception as e:
            logger.error(f"[ERREUR] Erreur chargement modèle: {e}")
            # On ne tente plus de télécharger en douce. On arrête tout.
            raise RuntimeError(
                f"Modèle {model_name} introuvable dans le cache. "
                "Veuillez vous connecter à internet une première fois "
                "pour télécharger le modèle, ou copier le modèle manuellement "
                "dans le dossier ./data/embeddings_cache."
            ) from e
    
    def _get_cache_key(self, text: str) -> str:
        """Génère une clé de cache pour un texte"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _load_from_cache(self, key: str) -> np.ndarray:
        """Charge un embedding depuis le cache"""
        cache_file = os.path.join(self.cache_dir, f"{key}.npy")
        if os.path.exists(cache_file):
            return np.load(cache_file)
        return None
    
    def _save_to_cache(self, key: str, embedding: np.ndarray):
        """Sauvegarde un embedding dans le cache"""
        cache_file = os.path.join(self.cache_dir, f"{key}.npy")
        np.save(cache_file, embedding)
    
    def generate(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """Génère les embeddings avec cache et gestion de la mémoire"""
        if not texts:
            return np.array([])
        
        embeddings = [None] * len(texts)
        uncached_texts = []
        uncached_indices = []
        
        # Vérifier le cache
        for i, text in enumerate(texts):
            key = self._get_cache_key(text)
            cached = self._load_from_cache(key)
            if cached is not None:
                embeddings[i] = cached
            else:
                uncached_texts.append(text)
                uncached_indices.append(i)
        
        # Générer les embeddings non encore en cache
        if uncached_texts:
            # Traiter par batch pour éviter les MemoryError
            batch_size = 32
            for start in range(0, len(uncached_texts), batch_size):
                batch = uncached_texts[start:start+batch_size]
                try:
                    batch_embeddings = self.model.encode(
                        batch,
                        normalize_embeddings=True,
                        show_progress_bar=show_progress,
                        batch_size=batch_size
                    )
                    for idx, embedding in zip(uncached_indices[start:start+batch_size], batch_embeddings):
                        key = self._get_cache_key(texts[idx])
                        self._save_to_cache(key, embedding)
                        embeddings[idx] = embedding
                except MemoryError:
                    # Réduire la taille du batch si mémoire insuffisante
                    print("[WARN] Mémoire insuffisante, traitement un par un...")
                    for idx, text in zip(uncached_indices[start:start+batch_size], batch):
                        embedding = self.model.encode(
                            [text],
                            normalize_embeddings=True,
                            show_progress_bar=False
                        )[0]
                        key = self._get_cache_key(texts[idx])
                        self._save_to_cache(key, embedding)
                        embeddings[idx] = embedding
        
        return np.array(embeddings)
    
    def generate_single(self, text: str) -> np.ndarray:
        """Génère l'embedding pour un seul texte"""
        result = self.generate([text], show_progress=False)
        return result[0] if len(result) > 0 else np.zeros(384)
    
    def get_dimension(self) -> int:
        """Retourne la dimension des embeddings"""
        return self.model.get_sentence_embedding_dimension()

import os
import hashlib
import pickle
import numpy as np
import logging
from typing import List

logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        # Mode offline pour éviter de télécharger à chaque fois
        os.environ["HF_HUB_OFFLINE"] = "1"
        self.cache_dir = "./data/embeddings_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
        self.model = SentenceTransformer(model_name, cache_folder=self.cache_dir, local_files_only=True)
    
    def generate(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """Génère les embeddings par batch avec cache disque."""
        if not texts: return np.array([])
        
        results = [None] * len(texts)
        uncached_idx = []
        
        # 1. Vérifier le cache
        for i, text in enumerate(texts):
            key = hashlib.md5(text.encode('utf-8')).hexdigest()
            cache_file = os.path.join(self.cache_dir, f"{key}.npy")
            if os.path.exists(cache_file):
                results[i] = np.load(cache_file)
            else:
                uncached_idx.append(i)
                
        # 2. Calculer les nouveaux en batch
        if uncached_idx:
            uncached_texts = [texts[i] for i in uncached_idx]
            new_embeddings = self.model.encode(
                uncached_texts,
                batch_size=32,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
                normalize_embeddings=True
            )
            for idx, emb in zip(uncached_idx, new_embeddings):
                key = hashlib.md5(texts[idx].encode('utf-8')).hexdigest()
                cache_file = os.path.join(self.cache_dir, f"{key}.npy")
                np.save(cache_file, emb)
                results[idx] = emb
                
        return np.vstack(results).astype('float32')

    def generate_single(self, text: str) -> np.ndarray:
        return self.generate([text], show_progress=False)[0]

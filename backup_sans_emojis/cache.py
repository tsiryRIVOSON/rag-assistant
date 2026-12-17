# src/core/cache.py
import hashlib
import json
from typing import Optional
import pickle

class QueryCache:
    """Cache pour requêtes fréquentes"""
    
    def __init__(self, cache_file: str = "query_cache.pkl"):
        self.cache_file = cache_file
        self.cache = {}
        self.load_cache()
    
    def _hash_query(self, query: str) -> str:
        """Hash une requête"""
        return hashlib.md5(query.encode()).hexdigest()
    
    def get(self, query: str) -> Optional[dict]:
        """Récupère une réponse en cache"""
        query_hash = self._hash_query(query)
        return self.cache.get(query_hash)
    
    def set(self, query: str, response: dict):
        """Met en cache une réponse"""
        query_hash = self._hash_query(query)
        self.cache[query_hash] = response
        self.save_cache()
    
    def load_cache(self):
        """Charge le cache depuis le disque"""
        try:
            with open(self.cache_file, 'rb') as f:
                self.cache = pickle.load(f)
        except:
            self.cache = {}
    
    def save_cache(self):
        """Sauvegarde le cache sur disque"""
        with open(self.cache_file, 'wb') as f:
            pickle.dump(self.cache, f)
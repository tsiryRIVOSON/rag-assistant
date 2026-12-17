# src/retrieval/hybrid_search.py
import numpy as np
from rank_bm25 import BM25Okapi
from typing import List, Dict
import hashlib

class HybridSearch:
    """Recherche hybride optimisée avec cache"""
    
    def __init__(self, vector_store, weight_dense: float = 0.7):
        self.vector_store = vector_store
        self.weight_dense = weight_dense
        self.bm25 = None
        self.cache_hash = None
        self.documents_cache = []
    
    def _get_documents_hash(self, documents: List[str]) -> str:
        """Calcule un hash des documents pour détecter les changements"""
        content = "".join(documents)
        return hashlib.md5(content.encode()).hexdigest()
    
    def _build_bm25_index(self, documents: List[str]):
        """Construit l'index BM25 si nécessaire"""
        if not documents:
            self.bm25 = None
            return
        
        current_hash = self._get_documents_hash(documents)
        
        # Si les documents n'ont pas changé, on ne reconstruit pas
        if self.bm25 is not None and self.cache_hash == current_hash:
            return
        
        tokenized_docs = [doc.split() for doc in documents]
        self.bm25 = BM25Okapi(tokenized_docs)
        self.documents_cache = documents
        self.cache_hash = current_hash
        print(f"[OK] Index BM25 construit/actualisé avec {len(documents)} documents")
    
    def search(self, query: str, embedding: np.ndarray, k: int = 10) -> List[Dict]:
        """Recherche hybride complète"""
        
        # 1. Recherche dense
        dense_results = self.vector_store.search(embedding, k=k)
        
        if not dense_results:
            return []
        
        # Extraire les textes des résultats denses
        dense_texts = [r['text'] for r in dense_results]
        
        # 2. Construire l'index BM25 (si nécessaire)
        self._build_bm25_index(dense_texts)
        
        # 3. Recherche BM25
        bm25_scores = []
        if self.bm25 is not None:
            bm25_scores = self.bm25.get_scores(query.split())
        else:
            bm25_scores = [0.0] * len(dense_texts)
        
        # 4. Fusion des résultats
        results = []
        for i, result in enumerate(dense_results):
            dense_score = 1 - result.get('score', 0)
            bm25_score = bm25_scores[i] if i < len(bm25_scores) else 0.0
            hybrid_score = (self.weight_dense * dense_score) + ((1 - self.weight_dense) * bm25_score)
            
            results.append({
                'text': result['text'],
                'score': hybrid_score,
                'metadata': result.get('metadata', {})
            })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:k]

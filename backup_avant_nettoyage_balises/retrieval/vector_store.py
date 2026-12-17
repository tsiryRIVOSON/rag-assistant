# src/retrieval/vector_store.py - Remplacé par FAISS (stable)
import os
import pickle
import numpy as np
import faiss
from typing import List, Dict, Optional

class VectorStore:
    """
    Base vectorielle avec FAISS (remplace chromadb)
    - Stable sur Windows
    - Pas de conflit de bibliothèques natives
    - Persistance via pickle
    """
    
    def __init__(self, persist_directory: str = "./data/vector_store_faiss"):
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        self.index_path = os.path.join(persist_directory, "index.faiss")
        self.data_path = os.path.join(persist_directory, "data.pkl")
        
        # Données
        self.texts = []
        self.metadatas = []
        self.ids = []
        self.next_id = 0
        self.dimension = 384  # Dimension des embeddings all-MiniLM-L6-v2
        
        # Charger si existe
        self._load()
        print(f"[OK] Base vectorielle FAISS initialisee: {persist_directory}")
    
    def _load(self):
        """Charge l'index et les données depuis le disque"""
        if os.path.exists(self.index_path) and os.path.exists(self.data_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.data_path, 'rb') as f:
                    data = pickle.load(f)
                self.texts = data['texts']
                self.metadatas = data['metadatas']
                self.ids = data['ids']
                self.next_id = data['next_id']
                print(f"[OK] {len(self.texts)} documents charges depuis {self.persist_directory}")
            except Exception as e:
                print(f"[WARN] Reinitialisation : {e}")
                self._create_empty()
        else:
            self._create_empty()
    
    def _create_empty(self):
        """Cree un index vide"""
        self.index = faiss.IndexFlatIP(self.dimension)  # IP = Inner Product (cosine si normalisé)
        self.texts = []
        self.metadatas = []
        self.ids = []
        self.next_id = 0
    
    def _save(self):
        """Sauvegarde l'index et les données"""
        faiss.write_index(self.index, self.index_path)
        with open(self.data_path, 'wb') as f:
            pickle.dump({
                'texts': self.texts,
                'metadatas': self.metadatas,
                'ids': self.ids,
                'next_id': self.next_id,
            }, f)
    
    def add(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict] = None) -> bool:
        """Ajoute des documents (retourne True si ajoute, False si deja present)"""
        if metadata is None:
            metadata = [{} for _ in texts]
        
        if len(embeddings) == 0:
            return False
        
        # Verifier les doublons
        existing_names = set(m.get('name') for m in self.metadatas if m)
        new_texts, new_metas, new_vecs = [], [], []
        for emb, text, meta in zip(embeddings, texts, metadata):
            if meta.get('name') in existing_names:
                continue
            new_texts.append(text)
            new_metas.append(meta)
            new_vecs.append(emb)
        
        if not new_texts:
            print(f"[WARN] Tous les documents existent deja")
            return False
        
        # Normaliser pour cosine similarity
        vecs = np.array(new_vecs, dtype='float32')
        faiss.normalize_L2(vecs)
        
        # Ajouter a FAISS
        self.index.add(vecs)
        
        # Ajouter aux metadonnees
        for text, meta in zip(new_texts, new_metas):
            self.texts.append(text)
            self.metadatas.append(meta)
            self.ids.append(str(self.next_id))
            self.next_id += 1
        
        self._save()
        print(f"[OK] {len(new_texts)} chunks ajoutes pour {new_metas[0].get('name', '?')}")
        return True
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict]:
        """Recherche par similarite"""
        if self.index.ntotal == 0:
            return []
        
        # Normaliser la requete
        query = np.array([query_embedding], dtype='float32')
        faiss.normalize_L2(query)
        
        # Rechercher
        k = min(k, self.index.ntotal)
        scores, indices = self.index.search(query, k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            results.append({
                "text": self.texts[idx],
                "score": float(score),
                "metadata": self.metadatas[idx],
                "id": self.ids[idx]
            })
        return results
    
    def list_documents(self) -> List[Dict]:
        """Liste tous les documents (groupe par nom)"""
        seen = set()
        docs = []
        for text, meta, doc_id in zip(self.texts, self.metadatas, self.ids):
            name = meta.get('name', 'Document sans nom') if meta else 'Document sans nom'
            if name not in seen:
                seen.add(name)
                docs.append({
                    "id": doc_id,
                    "name": name,
                    "progress": 1.0,
                    "chunks": 1,
                    "text_preview": text[:100] + "..." if text else ""
                })
        return docs
    
    def delete_document(self, doc_name: str) -> bool:
        """Supprime tous les chunks d'un document par nom"""
        if not self.texts:
            return False
        
        # Garder ceux qui ne correspondent pas
        keep_indices = [i for i, m in enumerate(self.metadatas) if m.get('name') != doc_name]
        
        if len(keep_indices) == len(self.texts):
            print(f"[WARN] Document '{doc_name}' non trouve")
            return False
        
        # Reconstruire
        new_texts = [self.texts[i] for i in keep_indices]
        new_metas = [self.metadatas[i] for i in keep_indices]
        new_ids = [self.ids[i] for i in keep_indices]
        
        # Reconstruire l'index
        self.index = faiss.IndexFlatIP(self.dimension)
        if new_texts:
            # Recalculer les embeddings depuis les textes
            from core.embeddings import EmbeddingGenerator
            emb = EmbeddingGenerator()
            vecs = np.array(emb.generate(new_texts, show_progress=False), dtype='float32')
            faiss.normalize_L2(vecs)
            self.index.add(vecs)
        
        self.texts = new_texts
        self.metadatas = new_metas
        self.ids = new_ids
        
        self._save()
        print(f"[OK] Document '{doc_name}' supprime")
        return True
    
    def get_collection_info(self) -> Dict:
        """Info sur la collection"""
        return {
            "name": "faiss",
            "count": len(self.texts),
            "dimension": self.dimension,
        }
    
    def optimize(self):
        """Optimisation (no-op pour FAISS)"""
        pass

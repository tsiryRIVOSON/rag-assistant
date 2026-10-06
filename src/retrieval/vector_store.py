# src/retrieval/vector_store.py
import chromadb
from chromadb.config import Settings
import numpy as np
from typing import List, Dict, Optional
import os
import uuid

class VectorStore:
    """Base vectorielle persistante avec la nouvelle API ChromaDB"""
    
    def __init__(self, collection_name: str = "documents", persist_directory: str = "./data/vector_store"):
        """
        Initialise la base vectorielle avec la nouvelle API ChromaDB
        
        Args:
            collection_name: Nom de la collection
            persist_directory: Dossier de persistance
        """
        # Créer le dossier si nécessaire
        os.makedirs(persist_directory, exist_ok=True)
        
        # Nouvelle API ChromaDB (>= v0.5.0)
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,  # Désactiver la télémetrie
                chroma_server_grpc_max_message_length=104857600  # 100MB max
            )
        )
        
        # Créer ou récupérer la collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        
        print(f"✅ Base vectorielle initialisée: {persist_directory}")
    
    # Dans src/retrieval/vector_store.py - méthode add() modifiée
    def add(self, embeddings: np.ndarray, texts: List[str], metadata: List[Dict] = None):
        """Ajoute des documents avec vérification des doublons"""
        if metadata is None:
            metadata = [{} for _ in texts]
        
        # Vérifier si le document existe déjà (basé sur le nom du fichier) càd empêcher les doublons à l'indexation
        existing_docs = self.list_documents()
        existing_names = [doc['name'] for doc in existing_docs]
        
        ids = []
        new_texts = []
        new_metadata = []
        new_embeddings = []
        
        for i, (embedding, text, meta) in enumerate(zip(embeddings, texts, metadata)):
            # Si le document existe déjà, on l'ignore
            if meta.get('name') in existing_names:
                print(f"⚠️ Document '{meta.get('name')}' déjà indexé, ignoré")
                continue
            
            ids.append(str(uuid.uuid4()))
            new_texts.append(text)
            new_metadata.append(meta)
            new_embeddings.append(embedding)
        
        if not ids:
            print("⚠️ Aucun nouveau document à ajouter")
            return
        
        self.collection.add(
            embeddings=np.array(new_embeddings).tolist(),
            documents=new_texts,
            metadatas=new_metadata,
            ids=ids
        )
        
        print(f"✅ {len(ids)} nouveaux documents ajoutés")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict]:
        """Recherche par similarité"""
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=k
        )
        
        # Formater les résultats
        formatted_results = []
        if results['documents'] and results['documents'][0]:
            for doc, dist, meta, doc_id in zip(
                results['documents'][0],
                results['distances'][0],
                results['metadatas'][0],
                results['ids'][0]
            ):
                formatted_results.append({
                    "text": doc,
                    "score": 1 - dist,  # Convertir distance en score
                    "metadata": meta,
                    "id": doc_id
                })
        
        return formatted_results
    
    # src/retrieval/vector_store.py - méthode list_documents() corrigée
    def list_documents(self) -> List[Dict]:
        """Liste tous les documents dans la collection"""
        try:
            results = self.collection.get()
            docs = []
            
            # Si pas de résultats, retourner liste vide
            if not results['documents']:
                return docs
            
            for doc, meta, doc_id in zip(
                results['documents'],
                results['metadatas'],
                results['ids']
            ):
                # ✅ Récupérer le nom depuis les métadonnées, ou utiliser un fallback
                name = "Document sans nom"
                if meta and isinstance(meta, dict):
                    name = meta.get("name", "Document sans nom")
                    # Si le nom est encore vide ou "unknown", on utilise l'ID
                    if not name or name == "unknown":
                        name = f"Document {doc_id[:8]}"
                
                docs.append({
                    "id": doc_id,
                    "name": name,
                    "progress": 1.0,  # Toujours 100% car déjà indexé
                    "chunks": 1,
                    "text_preview": doc[:100] + "..." if doc else ""
                })
            return docs
        except Exception as e:
            print(f"⚠️ Erreur lors de la liste des documents: {e}")
            return []
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Récupère un document par ID"""
        try:
            results = self.collection.get(ids=[doc_id])
            if results['documents'] and results['documents'][0]:
                return {
                    "id": doc_id,
                    "text": results['documents'][0],
                    "metadata": results['metadatas'][0] if results['metadatas'] else {}
                }
        except Exception as e:
            print(f"⚠️ Erreur récupération document {doc_id}: {e}")
        return None
    
    def delete(self, doc_id: str) -> bool:
        """Supprime un document"""
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception as e:
            print(f"⚠️ Erreur suppression {doc_id}: {e}")
            return False
    
    def get_collection_info(self) -> Dict:
        """Récupère les informations de la collection"""
        try:
            count = self.collection.count()
            return {
                "name": self.collection.name,
                "count": count,
                "metadata": self.collection.metadata
            }
        except Exception as e:
            print(f"⚠️ Erreur info collection: {e}")
            return {}
    
    def optimize(self):
        """Optimise la base vectorielle"""
        try:
            # Dans la nouvelle API, l'optimisation est automatique
            print("✅ Base vectorielle optimisée automatiquement")
        except Exception as e:
            print(f"⚠️ Erreur optimisation: {e}")
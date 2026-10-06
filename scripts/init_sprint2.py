# scripts/init_sprint2.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.settings import Config
from src.core.embeddings import EmbeddingGenerator
from src.retrieval.vector_store import VectorStore
import numpy as np

def init_pipeline():
    """Initialise le pipeline vectoriel"""
    print("🚀 Initialisation du pipeline vectoriel...")
    
    # 1. Initialiser le modèle d'embeddings
    print("📥 Initialisation du modèle d'embeddings...")
    embedder = EmbeddingGenerator(model_name="all-MiniLM-L6-v2")
    print(f"✅ Modèle chargé: {embedder.model.get_sentence_embedding_dimension()} dimensions")
    
    # 2. Initialiser la base vectorielle
    print("📦 Initialisation de la base vectorielle...")
    vector_store = VectorStore()
    print(f"✅ Base initialisée: {vector_store.get_collection_info()}")
    
    # 3. Tester avec des données
    test_texts = [
        "Ceci est un test de la base vectorielle.",
        "Le RAG est une technique puissante pour la génération augmentée par récupération.",
        "Les embeddings permettent de représenter le texte en vecteurs.",
    ]
    
    test_embeddings = embedder.generate(test_texts)
    vector_store.add(test_embeddings, test_texts, [{"test": True} for _ in test_texts])
    
    # 4. Tester la recherche
    query = "Qu'est-ce que le RAG?"
    query_embedding = embedder.generate_single(query)
    results = vector_store.search(query_embedding, k=2)
    
    print("\n✅ Test de recherche:")
    for result in results:
        print(f"  Score: {result['score']:.4f} - {result['text'][:50]}")
    
    print("\n🎉 Pipeline vectoriel initialisé avec succès!")

if __name__ == "__main__":
    init_pipeline()
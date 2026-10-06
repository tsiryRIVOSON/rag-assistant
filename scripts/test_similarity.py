# scripts/test_similarity.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.embeddings import EmbeddingGenerator
from src.retrieval.vector_store import VectorStore
import numpy as np
from typing import List, Dict

class SimilarityTest:
    """Test de recherche par similarité"""
    
    def __init__(self):
        self.embedder = EmbeddingGenerator()
        self.vector_store = VectorStore()
    
    def test_indexing(self, documents: List[str]):
        """Teste l'indexation de documents"""
        print("📊 Test d'indexation...")
        
        for i, doc in enumerate(documents):
            # Générer les embeddings
            embeddings = self.embedder.generate([doc])
            
            # Indexer avec métadonnées
            metadata = [{"filename": f"test_{i}.txt", "page": 1}]
            self.vector_store.add(embeddings, [doc], metadata)
            
            print(f"✅ Document {i} indexé")
    
    def test_search(self, query: str, top_k: int = 3):
        """Teste la recherche par similarité"""
        print(f"\n📊 Recherche: '{query}'")
        
        # Générer l'embedding de la requête
        query_embedding = self.embedder.generate_single(query)
        
        # Rechercher
        results = self.vector_store.search(query_embedding, k=top_k)
        
        for i, result in enumerate(results):
            print(f"\nResult {i+1}:")
            print(f"  Score: {result['score']:.4f}")
            print(f"  Texte: {result['text'][:100]}...")
            if result.get('metadata'):
                print(f"  Métadonnées: {result['metadata']}")
    
    def run_test(self):
        """Exécute le test complet"""
        # Documents de test
        test_docs = [
            "Le processus d'approbation des contrats comprend trois étapes : validation juridique, approbation du manager, et signature finale.",
            "La politique de sécurité exige des mots de passe complexes changés tous les 90 jours.",
            "Les ressources humaines sont gérées par Marie Dupont, DRH depuis 2020.",
            "Le département informatique est responsable de la maintenance des serveurs et des postes de travail.",
            "La procédure de gestion des incidents doit être suivie par tous les employés.",
            "Le budget annuel est approuvé lors de la réunion de décembre.",
        ]
        
        # Tester l'indexation
        self.test_indexing(test_docs)
        
        # Tester les recherches
        queries = [
            "Comment approuver un contrat?",
            "Quelle est la politique de mots de passe?",
            "Qui gère les ressources humaines?",
            "Comment gérer un incident informatique?",
        ]
        
        for query in queries:
            self.test_search(query)
            
            # Si ChromaDB, tester le nombre de résultats
            print(f"\n📊 Nombre total de documents: {len(test_docs)}")
        
        print("\n✅ Tests de similarité terminés avec succès")

if __name__ == "__main__":
    test = SimilarityTest()
    test.run_test()
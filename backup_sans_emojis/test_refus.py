# tests_sprints/sprint3/test_refus.py
# Sprint 3 - T2 : Test du refus (anti-hallucination)
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore

SEUIL_PERTINENCE = 0.45
TOP_K = 3

questions_hors_sujet = [
    "Quel est le prix du Bitcoin aujourd'hui ?",
    "Comment cuisiner une paella ?",
    "Qui a gagne la Coupe du Monde 2022 ?",
]

store = VectorStore(persist_directory="./data/vector_store_faiss_test")
embedder = EmbeddingGenerator()

print("=" * 70)
print("TEST DU REFUS (anti-hallucination)")
print("=" * 70)
print(f"Seuil de pertinence : {SEUIL_PERTINENCE}\n")

for question in questions_hors_sujet:
    query_emb = embedder.generate_single(question)
    results = store.search(query_emb, k=TOP_K)
    meilleur_score = results[0]["score"] if results else 0
    
    print(f"Question : {question}")
    print(f"  Meilleur score : {meilleur_score:.4f}")
    
    if meilleur_score < SEUIL_PERTINENCE:
        print(f"  -> [REFUS] Information non presente dans les documents fournis.\n")
    else:
        print(f"  -> [ACCEPTE] Le modele va repondre (mais on ne lui demande pas ici)\n")

print("=" * 70)
print("TEST TERMINE")
print("=" * 70)

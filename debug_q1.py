# debug_q1.py
import sys
sys.path.append('src')

from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore

store = VectorStore(persist_directory="./data/vector_store_faiss_test")
embedder = EmbeddingGenerator()

question = "Quel est le chiffre d'affaires de TechNova Solutions en 2025 ?"
query_emb = embedder.generate_single(question)
results = store.search(query_emb, k=5)

for i, r in enumerate(results):
    print(f"\n--- Chunk {i+1} (score: {r['score']:.4f}) ---")
    print(f"Document: {r['metadata'].get('name', '?')}")
    print(f"Texte: {r['text'][:300]}...")

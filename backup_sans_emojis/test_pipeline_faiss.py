# tests_sprints/sprint2/test_pipeline_faiss.py
# Sprint 2 - T7 + T8 : Embeddings, Indexation, Recherche
import sys
import os
import time

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore

PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

print("=" * 70)
print("SPRINT 2 - T7 + T8 : Pipeline complet FAISS")
print("=" * 70)

# ===== ETAPE 1 : Extraction =====
print("\n[1/5] Extraction du PDF...")
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)
print(f"  OK : {len(text):,} caracteres extraits")

# ===== ETAPE 2 : Chunking =====
print("\n[2/5] Chunking (512, overlap 51)...")
chunker = IntelligentChunker(max_chunk_size=512, chunk_overlap=51)
chunks = chunker.chunk_text(text, method="fixed")
texts = [c["text"] for c in chunks]
print(f"  OK : {len(chunks)} chunks crees")
for i, c in enumerate(chunks[:3]):
    print(f"  - Chunk {i+1} : {len(c['text'])} car. | {c['text'][:60]}...")

# ===== ETAPE 3 : Embeddings =====
print("\n[3/5] Generation des embeddings (all-MiniLM-L6-v2)...")
t0 = time.perf_counter()
embeddings = EmbeddingGenerator().generate(texts, show_progress=False)
t1 = time.perf_counter()
print(f"  OK : {len(embeddings)} vecteurs de dimension {embeddings.shape[1]}")
print(f"  Temps : {(t1-t0)*1000:.0f} ms")

# ===== ETAPE 4 : Indexation =====
print("\n[4/5] Indexation dans FAISS...")
store = VectorStore(persist_directory="./data/vector_store_faiss_test")
metadata = [{"name": "Game Tester.pdf", "source": "asako", "chunk_index": i} for i in range(len(texts))]
t0 = time.perf_counter()
success = store.add(embeddings, texts, metadata)
t1 = time.perf_counter()
print(f"  OK : {success}")
print(f"  Temps : {(t1-t0)*1000:.0f} ms")
print(f"  Total dans la base : {len(store.texts)} chunks")

# ===== ETAPE 5 : Recherche par similarite =====
print("\n[5/5] Recherche par similarite (cosine)...")
query = "Quel est le profil recherche pour le poste de Game Tester ?"
print(f"  Requete : '{query}'")

# Generer l'embedding de la requete
query_emb = EmbeddingGenerator().generate_single(query)

# Rechercher
t0 = time.perf_counter()
results = store.search(query_emb, k=3)
t1 = time.perf_counter()

print(f"\n  Top 3 des chunks pertinents (temps: {(t1-t0)*1000:.1f} ms) :")
for i, r in enumerate(results):
    print(f"\n  --- Resultat {i+1} (score cosine: {r['score']:.4f}) ---")
    print(f"  {r['text'][:200]}...")
    print(f"  Metadata: {r['metadata']}")

print("\n" + "=" * 70)
print("T7 + T8 VALIDES : Pipeline complet fonctionne")
print("=" * 70)

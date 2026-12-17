# tests_sprints/sprint2/test_chunking.py
# Sprint 2 - Tache 1 a 4 : Comparaison des tailles de chunks
import sys
import os
import time

# Adapter le sys.path : le script est dans tests_sprints/sprint2/
# Il faut remonter de 3 niveaux pour atteindre la racine du projet, puis ajouter src/
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker

# ===== CONFIGURATION =====
PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

print("=" * 70)
print("SPRINT 2 - TACHE 1 a 4 : Comparaison des tailles de chunks")
print("=" * 70)

# ===== ETAPE 1 : Extraction du texte =====
print(f"\n[1/2] Lecture du PDF : {PDF_PATH}")
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)
print(f"      OK : {len(text):,} caracteres extraits\n")

# ===== ETAPE 2 : Tester les 3 tailles x 2 overlaps =====
print("[2/2] Test des combinaisons (taille x overlap) :")
print("-" * 70)
print(f"{'Taille':>8} | {'Overlap':>8} | {'Nb chunks':>10} | {'Long. moy.':>10} | {'Temps (ms)':>10}")
print("-" * 70)

results = []

for size in [256, 512, 1024]:
    for overlap_pct in [0.1, 0.2]:
        overlap = int(size * overlap_pct)
        chunker = IntelligentChunker(max_chunk_size=size, chunk_overlap=overlap)
        
        t0 = time.perf_counter()
        chunks = chunker.chunk_text(text, method="fixed")
        t1 = time.perf_counter()
        
        avg_len = sum(len(c["text"]) for c in chunks) / len(chunks) if chunks else 0
        elapsed_ms = (t1 - t0) * 1000
        
        print(f"{size:>8} | {overlap_pct*100:>7.0f}% | {len(chunks):>10} | {avg_len:>10.0f} | {elapsed_ms:>10.2f}")
        
        results.append({
            "taille": size,
            "overlap_pct": int(overlap_pct * 100),
            "overlap": overlap,
            "nb_chunks": len(chunks),
            "longueur_moy": avg_len,
            "temps_ms": elapsed_ms
        })

print("-" * 70)

# ===== ANALYSE =====
print("\n" + "=" * 70)
print("ANALYSE")
print("=" * 70)

# Taille la plus efficace (moins de chunks)
min_chunks = min(results, key=lambda r: r["nb_chunks"])
print(f"\nPlus petit nombre de chunks : taille={min_chunks['taille']}, overlap={min_chunks['overlap_pct']}% -> {min_chunks['nb_chunks']} chunks")

# Taille la plus rapide
fastest = min(results, key=lambda r: r["temps_ms"])
print(f"Plus rapide : taille={fastest['taille']}, overlap={fastest['overlap_pct']}% -> {fastest['temps_ms']:.2f}ms")

print("\n" + "=" * 70)
print("RECOMMANDATION")
print("=" * 70)
print("""
Pour un RAG equilibre :
- Chunk size = 512 (bon compromis precision / contexte)
- Overlap = 10% (50 caracteres pour 512)
- Total chunks ~ 6 pour ce document

Pour un RAG precis (reponses courtes) :
- Chunk size = 256
- Overlap = 20% (51 caracteres pour 256)
- Plus de chunks mais chacun tres cible

Pour un RAG contextuel (resumes) :
- Chunk size = 1024
- Overlap = 10% (102 chars pour 1024)
- Moins de chunks mais chacun tres riche
""")
print("=" * 70)


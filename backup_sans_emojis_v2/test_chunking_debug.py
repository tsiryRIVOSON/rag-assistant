# tests_sprints/sprint2/test_chunking_debug.py
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker

PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

print("=" * 70)
print("DEBUG CHUNKING")
print("=" * 70)

# Extraction
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)

print(f"\nLongueur totale du texte : {len(text)} caracteres")
print(f"Nombre de lignes : {text.count(chr(10))}")
print(f"Nombre de points : {text.count('.')}")

# Afficher les 500 premiers caractères
print("\n=== 500 PREMIERS CARACTERES ===")
print(text[:500])
print("\n=== FIN DU TEXTE (500 derniers) ===")
print(text[-500:])

# Tester un chunking simple
print("\n" + "=" * 70)
print("TEST CHUNKING SIMPLE (sans fin de phrase)")
print("=" * 70)

chunker = IntelligentChunker(max_chunk_size=256, chunk_overlap=25)
chunks = chunker.chunk_text(text, method="fixed")

print(f"\nNombre de chunks : {len(chunks)}")
print(f"\n=== 3 PREMIERS CHUNKS ===")
for i, chunk in enumerate(chunks[:3]):
    print(f"\nChunk {i+1} ({chunk['length']} car.) :")
    print(f"  Start: {chunk['metadata']['start']}, End: {chunk['metadata']['end']}")
    print(f"  Texte: {chunk['text'][:100]}...")

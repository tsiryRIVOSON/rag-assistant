# tests_sprints/sprint2/test_chunking_brut.py
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from core.document_processor import DocumentProcessor

PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

# Extraction
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)

print(f"Texte : {len(text)} caracteres\n")

# ===== CHUNKING MANUEL (sans ta classe) =====
def chunk_manuel(text, size, overlap):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        start = end - overlap
        if start >= end:  # sécurité
            start = end
    return chunks

# Test pour 256, 512, 1024
for size in [256, 512, 1024]:
    overlap = int(size * 0.1)
    chunks = chunk_manuel(text, size, overlap)
    avg = sum(len(c) for c in chunks) / len(chunks) if chunks else 0
    print(f"size={size}, overlap={overlap} -> {len(chunks)} chunks, longueur moy={avg:.0f}")

print("\n=== Si ces resultats sont coherents, le bug est dans IntelligentChunker ===")
print("=== Si ces resultats sont incoherents, le bug est dans le texte extrait ===")

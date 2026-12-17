# test_extract.py
# Script de test : extrait le texte d'un PDF et l'affiche dans la console
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor

# ==== CONFIGURATION ====
# Remplace par le chemin de ton PDF
PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

if not os.path.exists(PDF_PATH):
    print(f"[ERREUR] Fichier introuvable : {PDF_PATH}")
    print("Modifie la variable PDF_PATH dans ce script.")
    sys.exit(1)

print(f"[DOC] Lecture de : {PDF_PATH}")
print("=" * 60)

# ==== EXTRACTION ====
dp = DocumentProcessor()
with open(PDF_PATH, "rb") as f:
    text = dp.extract_text(f)

print(f"[OK] Texte extrait : {len(text):,} caractères")
print("=" * 60)
print(text[:2000])
print("=" * 60)
if len(text) > 2000:
    print(f"... (et {len(text) - 2000:,} caractères supplémentaires)")


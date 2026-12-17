# test_ollama_rag.py
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates

# ===== CONFIGURATION =====
PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"
QUESTION = "Resume ce document en 3 phrases."

if not os.path.exists(PDF_PATH):
    print(f"ERREUR : Fichier introuvable : {PDF_PATH}")
    sys.exit(1)

# ===== ETAPE 1 : Extraction =====
print(f"Lecture de : {PDF_PATH}")
dp = DocumentProcessor()
with open(PDF_PATH, "rb") as f:
    text = dp.extract_text(f)
print(f"OK : {len(text):,} caracteres extraits")

# ===== ETAPE 2 : Connexion Ollama =====
print(f"\nConnexion a Ollama (modele qwen:0.5b)...")
client = OllamaClient(model_name="qwen:0.5b")
print("OK : Ollama pret")

# ===== ETAPE 3 : Envoi du prompt =====
print(f"\nQuestion : {QUESTION}")
print("Generation en cours...\n")

template = PromptTemplates().get_template("rag")
response = client.generate(
    prompt=QUESTION,
    context=[text[:1000]],
    template=template,
    temperature=0.7
)

# ===== ETAPE 4 : Affichage =====
print("=" * 60)
print("REPONSE :")
print("=" * 60)
print(response)
print("=" * 60)


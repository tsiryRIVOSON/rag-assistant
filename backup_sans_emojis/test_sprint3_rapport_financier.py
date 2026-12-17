# tests_sprints/sprint3/test_sprint3_rapport_financier.py
# Sprint 3 - Test complet avec le rapport financier uniquement
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates

# ===== CONFIGURATION =====
PDF_PATH = "data/documents_a_indexer/rapport_financier_technova_2025.pdf"
SEUIL_PERTINENCE = 0.45
TOP_K = 5

print("=" * 70)
print("SPRINT 3 - TEST COMPLET AVEC RAPPORT FINANCIER")
print("=" * 70)
print(f"Document : {PDF_PATH}")
print(f"Seuil de pertinence : {SEUIL_PERTINENCE}")
print(f"Top K : {TOP_K}")
print()

# ===== ETAPE 1 : Extraction et indexation =====
print("[1/5] Extraction et indexation du PDF...")
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)
print(f"  OK : {len(text):,} caracteres extraits")

chunker = IntelligentChunker(max_chunk_size=512, chunk_overlap=100)
chunks = chunker.chunk_text(text, method="fixed")
texts = [c["text"] for c in chunks]
print(f"  OK : {len(chunks)} chunks crees")

embeddings = EmbeddingGenerator().generate(texts, show_progress=False)
print(f"  OK : {len(embeddings)} embeddings generes ({embeddings.shape[1]} dim.)")

store = VectorStore(persist_directory="./data/vector_store_rapport_test")
metadata = [{"name": "rapport_financier_technova_2025.pdf", "source": "technova", "chunk_index": i} for i in range(len(texts))]
store.add(embeddings, texts, metadata)
print(f"  OK : {len(store.texts)} chunks indexes dans FAISS")
print()

# ===== ETAPE 2 : Questions de test =====
questions = [
    {
        "type": "PERTINENTE",
        "question": "Quel est le chiffre d'affaires de TechNova Solutions en 2025 ?",
        "attendu": "Reponse avec citations"
    },
    {
        "type": "PERTINENTE",
        "question": "Quels sont les principaux risques identifies pour 2026 ?",
        "attendu": "Reponse avec citations"
    },
    {
        "type": "PERTINENTE",
        "question": "Quelle est la repartition du chiffre d'affaires par activite ?",
        "attendu": "Reponse avec citations"
    },
    {
        "type": "HORS-SUJET",
        "question": "Quel est le prix du Bitcoin aujourd'hui ?",
        "attendu": "REFUS (information non presente)"
    },
    {
        "type": "HORS-SUJET",
        "question": "Comment cuisiner une paella ?",
        "attendu": "REFUS (information non presente)"
    },
    {
        "type": "HORS-SUJET",
        "question": "Qui a gagne la Coupe du Monde 2022 ?",
        "attendu": "REFUS (information non presente)"
    },
]

# ===== ETAPE 3 : Traitement =====
client = OllamaClient(model_name="phi3")
template = PromptTemplates().get_template("rag")

print("[2/5] Traitement des questions...")
print("=" * 70)

for i, q in enumerate(questions):
    print(f"\n--- Question {i+1}/{len(questions)} [{q['type']}] ---")
    print(f"Question : {q['question']}")
    print(f"Attendu : {q['attendu']}")
    
    # Embedding de la question
    query_emb = EmbeddingGenerator().generate_single(q["question"])
    
    # Recherche
    results = store.search(query_emb, k=TOP_K)
    meilleur_score = results[0]["score"] if results else 0
    
    print(f"Meilleur score : {meilleur_score:.4f}")
    
    if meilleur_score < SEUIL_PERTINENCE:
        print(f"-> [REFUS] Le score ({meilleur_score:.4f}) est inferieur au seuil ({SEUIL_PERTINENCE})")
        print(f"   Reponse : Information non presente dans les documents fournis.")
    else:
        print(f"-> [ACCEPTE] Score suffisant")
        print(f"   Top {TOP_K} chunks retournes :")
        for j, r in enumerate(results):
            print(f"   --- Chunk {j+1} (score: {r['score']:.4f}) ---")
            print(f"   {r['text'][:200]}...")
            print()
        
        # Construction du contexte
        context = "\n\n".join([
            f"[Document: {r['metadata']['name']}, Chunk: {r['metadata']['chunk_index']}]\n{r['text']}"
            for r in results
        ])
        
        # Generation
        print(f"   Generation en cours...")
        response = client.generate(
            prompt=q["question"],
            context=[context],
            template=template,
            temperature=0.1
        )
        
        print(f"\n   REPONSE :")
        print("   " + response.replace("\n", "\n   "))
        
        # Verification des citations
        if "Source" in response or "source" in response:
            print(f"\n   [OK] La reponse contient des citations")
        else:
            print(f"\n   [WARN] Pas de citation explicite")

# ===== ETAPE 4 : Resume =====
print("\n" + "=" * 70)
print("[5/5] TEST TERMINE")
print("=" * 70)
print(f"""
RESUME :
- Document : rapport_financier_technova_2025.pdf ({len(chunks)} chunks)
- Questions pertinentes : 3 (doivent avoir des reponses citees)
- Questions hors-sujet : 3 (doivent etre refusees)
- Seuil : {SEUIL_PERTINENCE}

Si les 3 questions pertinentes ont des reponses citees,
et les 3 questions hors-sujet sont refusees,
ALORS LE SPRINT 3 EST VALIDE avec ce seul PDF.
""")

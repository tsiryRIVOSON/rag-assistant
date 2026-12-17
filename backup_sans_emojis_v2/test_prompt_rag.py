# tests_sprints/sprint3/test_prompt_rag.py
# Sprint 3 - T1 a T4 : Prompt RAG strict + refus + citations
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates

PDF_PATH = "data/documents_a_indexer/Game Tester chez Earnne _ Asako.mg.pdf"

SEUIL_PERTINENCE = 0.45
TOP_K = 3

print("=" * 70)
print("SPRINT 3 - T1 a T4 : Prompt RAG strict + refus + citations")
print("=" * 70)

print("\n[1/5] Indexation du PDF...")
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)
chunker = IntelligentChunker(max_chunk_size=512, chunk_overlap=51)
chunks = chunker.chunk_text(text, method="fixed")
texts = [c["text"] for c in chunks]
embeddings = EmbeddingGenerator().generate(texts, show_progress=False)
store = VectorStore(persist_directory="./data/vector_store_faiss_test")
store.add(embeddings, texts, [{"name": "Game Tester.pdf", "source": "asako", "chunk_index": i} for i in range(len(texts))])
print(f"  OK : {len(chunks)} chunks indexes")

print("\n[2/5] Generation du prompt RAG strict...")
query = "Quel est le profil recherche pour le poste de Game Tester ?"
print(f"  Question : {query}")

query_emb = EmbeddingGenerator().generate_single(query)
results = store.search(query_emb, k=TOP_K)

print("\n[3/5] Verification du seuil de pertinence...")
print(f"  Seuil : {SEUIL_PERTINENCE}")
for i, r in enumerate(results):
    print(f"  - Chunk {i+1} : score = {r['score']:.4f}")

meilleur_score = results[0]["score"] if results else 0

if meilleur_score < SEUIL_PERTINENCE:
    print(f"\n  [REFUS] Le meilleur score ({meilleur_score:.4f}) est inferieur au seuil ({SEUIL_PERTINENCE})")
    print(f"  Reponse : Information non presente dans les documents fournis.")
else:
    print(f"\n  [OK] Score suffisant ({meilleur_score:.4f} >= {SEUIL_PERTINENCE})")
    
    print("\n[4/5] Construction du prompt strict...")
    context = "\n\n".join([
        f"[Document: {r['metadata']['name']}, Chunk: {r['metadata']['chunk_index']}]\n{r['text']}"
        for r in results
    ])
    
    template = PromptTemplates().get_template("rag")
    print("  Template system :")
    print("  " + template["system"][:250] + "...")
    
    print("\n[5/5] Generation de la reponse avec Ollama (phi3)...")
    client = OllamaClient(model_name="phi3")
    response = client.generate(
        prompt=query,
        context=[context],
        template=template,
        temperature=0.1
    )
    
    print("\n" + "=" * 70)
    print("REPONSE GENEREE :")
    print("=" * 70)
    print(response)
    print("=" * 70)
    
    print("\n[VERIFICATION] Presence de citations dans la reponse :")
    if "Source" in response or "source" in response:
        print("  [OK] La reponse contient des citations")
    else:
        print("  [WARN] La reponse ne contient pas de citations explicites")
    
    if "Information non presente" in response:
        print("  [INFO] Le modele a refuse de repondre (anti-hallucination)")

print("\n" + "=" * 70)
print("Sprint 3 - T1 a T4 : TEST TERMINE")
print("=" * 70)

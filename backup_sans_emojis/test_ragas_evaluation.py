# tests_sprints/sprint5/test_ragas_evaluation.py
# Sprint 5 : Evaluation sur le benchmark (41 questions)
import sys
import os
import json
import time
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates
from evaluation.ragas_evaluator import RagasEvaluator

print("=" * 70)
print("SPRINT 5 : EVALUATION SUR LE BENCHMARK (41 QUESTIONS)")
print("=" * 70)

# ===== CHARGEMENT =====
PDF_PATH = "data/documents_a_indexer/rapport_financier_technova_2025.pdf"
BENCHMARK_PATH = "data/benchmark_ragas.json"

with open(BENCHMARK_PATH, "r", encoding="utf-8-sig") as f:
    benchmark = json.load(f)["questions"]

print(f"Benchmark : {len(benchmark)} questions")
print(f"Document : {PDF_PATH}")

# ===== INDEXATION =====
print("\n[1/3] Indexation du document...")
with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)
chunker = IntelligentChunker(max_chunk_size=512, chunk_overlap=51)
chunks = chunker.chunk_text(text, method="fixed")
texts = [c["text"] for c in chunks]
embeddings = EmbeddingGenerator().generate(texts, show_progress=False)
store = VectorStore(persist_directory="./data/vector_store_benchmark")
store.add(embeddings, texts, [{"name": "rapport_financier.pdf", "chunk": i} for i in range(len(texts))])
print(f"  {len(chunks)} chunks indexes")

# ===== EVALUATION =====
print("\n[2/3] Evaluation en cours...")
client = OllamaClient(model_name="phi3")
template = PromptTemplates().get_template("rag")
evaluator = RagasEvaluator(ollama_client=client)

results = []
start_time = time.time()

for i, item in enumerate(benchmark):
    question = item["question"]
    ground_truth = item["ground_truth"]
    
    # Afficher la progression toutes les 5 questions
    if (i + 1) % 5 == 0 or i == 0:
        elapsed = time.time() - start_time
        print(f"\n  [{i+1}/{len(benchmark)}] {question[:50]}... (temps: {elapsed:.0f}s)")
    
    # Recherche
    query_emb = EmbeddingGenerator().generate_single(question)
    context_results = store.search(query_emb, k=5)
    context = [r["text"] for r in context_results]
    
    # Generation
    response = client.generate(question, context, template, temperature=0.1)
    
    # Evaluation
    metrics = evaluator.evaluate(question, response, context)
    
    results.append({
        "question": question,
        "ground_truth": ground_truth,
        "response": response,
        "faithfulness": metrics["faithfulness"],
        "relevance": metrics["relevance"],
        "hallucination": metrics["hallucination"],
        "context_precision": metrics.get("context_precision", 0),
    })

elapsed = time.time() - start_time

# ===== RESULTATS =====
print("\n[3/3] Resultats globaux :")
print("=" * 70)

import numpy as np
avg_faith = np.mean([r["faithfulness"] for r in results])
avg_relev = np.mean([r["relevance"] for r in results])
avg_hallu = np.mean([r["hallucination"] for r in results])
avg_ctx_prec = np.mean([r["context_precision"] for r in results])

print(f"Fidelite moyenne     : {avg_faith:.2%}")
print(f"Pertinence moyenne   : {avg_relev:.2%}")
print(f"Hallucination moyenne: {avg_hallu:.2%}")
print(f"Precision contexte   : {avg_ctx_prec:.2%}")
print(f"Temps total          : {elapsed:.1f}s")
print(f"Temps par question   : {elapsed/len(results):.1f}s")

# Sauvegarde
output = {
    "timestamp": datetime.now().isoformat(),
    "nb_questions": len(results),
    "avg_faithfulness": float(avg_faith),
    "avg_relevance": float(avg_relev),
    "avg_hallucination": float(avg_hallu),
    "avg_context_precision": float(avg_ctx_prec),
    "total_time": elapsed,
    "results": results,
}

with open("data/benchmark_results.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("\nResultats sauvegardes dans data/benchmark_results.json")
print("=" * 70)

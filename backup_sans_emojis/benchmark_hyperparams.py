# tests_sprints/sprint6/benchmark_hyperparams.py
# Sprint 6 - T1 : Benchmark des hyperparamètres
import sys
import os
import time
import json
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
print("SPRINT 6 - T1 : BENCHMARK DES HYPERPARAMETRES")
print("=" * 70)

PDF_PATH = "data/documents_a_indexer/rapport_financier_technova_2025.pdf"

QUESTIONS = [
    "Quel est le chiffre d'affaires de 2025 ?",
    "Quel est le résultat net de 2025 ?",
    "Quelle est la marge brute en 2025 ?",
    "Quels sont les objectifs financiers pour 2026 ?",
    "Qui est le Président du conseil d'administration ?",
]

with open(PDF_PATH, "rb") as f:
    text = DocumentProcessor().extract_text(f)

client = OllamaClient(model_name="phi3")
template = PromptTemplates().get_template("rag")
evaluator = RagasEvaluator(ollama_client=client)

results = []

for chunk_size in [256, 512, 1024]:
    for k in [3, 5, 8]:
        for temp in [0.1, 0.7]:
            print(f"\n--- chunk_size={chunk_size}, k={k}, temp={temp} ---")
            
            chunker = IntelligentChunker(max_chunk_size=chunk_size, chunk_overlap=int(chunk_size*0.1))
            chunks = chunker.chunk_text(text, method="fixed")
            texts = [c["text"] for c in chunks]
            embeddings = EmbeddingGenerator().generate(texts, show_progress=False)
            
            store = VectorStore(persist_directory=f"./data/benchmark_temp")
            store.add(embeddings, texts, [{"name": "rapport.pdf", "chunk": i} for i in range(len(texts))])
            
            total_time = 0
            total_faith = 0
            total_relev = 0
            
            for question in QUESTIONS:
                start = time.time()
                query_emb = EmbeddingGenerator().generate_single(question)
                context_results = store.search(query_emb, k=k)
                context = [r["text"] for r in context_results]
                response = client.generate(question, context, template, temperature=temp)
                elapsed = time.time() - start
                
                metrics = evaluator.evaluate(question, response, context)
                
                total_time += elapsed
                total_faith += metrics["faithfulness"]
                total_relev += metrics["relevance"]
            
            avg_time = total_time / len(QUESTIONS)
            avg_faith = total_faith / len(QUESTIONS)
            avg_relev = total_relev / len(QUESTIONS)
            
            print(f"  Temps moyen: {avg_time:.1f}s | Fidélité: {avg_faith:.2%} | Pertinence: {avg_relev:.2%}")
            
            results.append({
                "chunk_size": chunk_size,
                "k": k,
                "temperature": temp,
                "avg_time": avg_time,
                "avg_faithfulness": avg_faith,
                "avg_relevance": avg_relev,
                "nb_chunks": len(chunks),
            })

with open("data/benchmark_hyperparams.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 70)
print("BENCHMARK TERMINE")
print(f"Resultats sauvegardes dans data/benchmark_hyperparams.json")
print("=" * 70)

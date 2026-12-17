# tests_sprints/sprint6/benchmark_latency.py
# Sprint 6 - T2 : Mesure des temps de réponse
import sys
import os
import time
import json

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates

print("=" * 70)
print("SPRINT 6 - T2 : MESURE DES TEMPS DE REPONSE")
print("=" * 70)

question = "Quel est le chiffre d'affaires de 2025 ?"

print(f"\nQuestion : {question}\n")

# 1. Embedding
start = time.time()
query_emb = EmbeddingGenerator().generate_single(question)
embedding_time = time.time() - start
print(f"1. Embedding : {embedding_time*1000:.0f} ms")

# 2. Recherche FAISS
store = VectorStore(persist_directory="./data/vector_store_faiss_test")
start = time.time()
results = store.search(query_emb, k=5)
search_time = time.time() - start
print(f"2. Recherche FAISS : {search_time*1000:.0f} ms")

# 3. Génération LLM
context = [r["text"] for r in results]
client = OllamaClient(model_name="phi3")
template = PromptTemplates().get_template("rag")
start = time.time()
response = client.generate(question, context, template, temperature=0.1)
generation_time = time.time() - start
print(f"3. Génération LLM : {generation_time:.1f}s")

total = embedding_time + search_time + generation_time
print(f"\nTOTAL : {total:.1f}s")
print(f"  - Embedding : {embedding_time/total*100:.1f}%")
print(f"  - Recherche : {search_time/total*100:.1f}%")
print(f"  - Génération : {generation_time/total*100:.1f}%")

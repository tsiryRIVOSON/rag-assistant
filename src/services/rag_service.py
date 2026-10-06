# src/services/rag_service.py
import asyncio
from typing import List, Dict
from datetime import datetime
import logging
import time

from ..llm.ollama_client import OllamaClient
from ..retrieval.hybrid_search import HybridSearch
from ..retrieval.vector_store import VectorStore
from ..core.embeddings import EmbeddingGenerator
from ..llm.prompt_templates import PromptTemplates
from ..llm.guardrails import SecurityGuardrails
from ..evaluation.ragas_evaluator import RagasEvaluator
from ..core.cache import QueryCache
from ..exceptions.custom_exceptions import LLMError, GuardrailViolation

logger = logging.getLogger(__name__)

class RAGService:
    """Service principal RAG"""
    
    def __init__(self):
        self.ollama = OllamaClient()
        self.vector_store = VectorStore()
        self.embedder = EmbeddingGenerator()
        self.hybrid_search = HybridSearch(self.vector_store)
        self.prompts = PromptTemplates()
        self.guardrails = SecurityGuardrails()
        self.evaluator = RagasEvaluator()
        self.cache = QueryCache()
        
        self.metrics = {
            "total_queries": 0,
            "total_latency": 0,
            "hallucination_count": 0,
            "cache_hits": 0,
            "cache_misses": 0
        }
    
    async def process_query(self, query: str, model: str = None, temperature: float = 0.7, top_k: int = 5) -> dict:
        """Traite une requête complète"""
        start_time = time.time()
        self.metrics["total_queries"] += 1
        
        try:
            # 1. Vérification sécurité
            if self.guardrails.check_prompt_injection(query):
                raise GuardrailViolation("Tentative d'injection détectée")
            
            # 2. Vérification cache
            cached = self.cache.get(query)
            if cached:
                self.metrics["cache_hits"] += 1
                cached["latency"] = time.time() - start_time
                return cached
            
            self.metrics["cache_misses"] += 1
            
            # 3. Génération embedding
            query_embedding = await asyncio.to_thread(self.embedder.generate_single, query)
            
            # 4. Recherche hybride
            context = await asyncio.to_thread(
                self.hybrid_search.search,
                query,
                query_embedding,
                top_k
            )
            
            # 5. Extraction contexte
            context_texts = [doc["text"] for doc in context]
            
            # 6. Génération réponse
            template = self.prompts.get_template("rag")
            response = await asyncio.to_thread(
                self.ollama.generate,
                query,
                context_texts,
                template
            )
            
            # 7. Vérification sensitive
            if self.guardrails.check_sensitive_data(response):
                response = self.guardrails.sanitize_response(response)
            
            # 8. Évaluation
            evaluation = await asyncio.to_thread(
                self.evaluator.evaluate,
                query,
                response,
                context_texts
            )
            
            # 9. Tracking hallucinations
            if evaluation["hallucination"] > 0.2:
                self.metrics["hallucination_count"] += 1
            
            # 10. Construction résultat
            result = {
                "answer": response,
                "sources": context,
                "metrics": evaluation,
                "latency": time.time() - start_time,
                "model": model or self.ollama.model_name,
                "timestamp": datetime.now().isoformat()
            }
            
            # 11. Mise en cache
            self.cache.set(query, result)
            
            # 12. Logging performance
            self.metrics["total_latency"] += result["latency"]
            logger.info(f"Query processed in {result['latency']:.2f}s - Hallucination: {evaluation['hallucination']:.2%}")
            
            return result
            
        except Exception as e:
            logger.error(f"Erreur traitement query: {e}")
            raise LLMError(f"Erreur traitement: {e}")
    
    async def change_model(self, model_name: str):
        """Change le modèle LLM"""
        try:
            self.ollama.change_model(model_name)
            self.cache = QueryCache()  # Vider cache
            logger.info(f"Modèle changé vers {model_name}")
        except Exception as e:
            raise LLMError(f"Erreur changement modèle: {e}", model_name)
    
    async def list_models(self) -> List[str]:
        """Liste les modèles disponibles"""
        return self.ollama.list_models()
    
    async def get_metrics(self) -> dict:
        """Récupère les métriques"""
        avg_latency = self.metrics["total_latency"] / self.metrics["total_queries"] if self.metrics["total_queries"] > 0 else 0
        
        return {
            **self.metrics,
            "avg_latency": avg_latency,
            "cache_hit_rate": self.metrics["cache_hits"] / (self.metrics["cache_hits"] + self.metrics["cache_misses"]) if (self.metrics["cache_hits"] + self.metrics["cache_misses"]) > 0 else 0,
            "hallucination_rate": self.metrics["hallucination_count"] / self.metrics["total_queries"] if self.metrics["total_queries"] > 0 else 0
        }
    
    async def evaluate_response(self, query: str, response: str) -> dict:
        """Évalue une réponse spécifique"""
        # Récupérer le contexte
        query_embedding = await asyncio.to_thread(self.embedder.generate_single, query)
        context = await asyncio.to_thread(
            self.hybrid_search.search,
            query,
            query_embedding,
            5
        )
        
        # Évaluer
        evaluation = await asyncio.to_thread(
            self.evaluator.evaluate,
            query,
            response,
            [doc["text"] for doc in context]
        )
        
        return evaluation
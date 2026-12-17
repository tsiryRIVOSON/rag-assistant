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
from ..llm.memory import ConversationMemory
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
        self.memory = ConversationMemory(max_messages=10)
        self.evaluator = RagasEvaluator()
        self.cache = QueryCache()
        
        self.metrics = {
            "total_queries": 0,
            "total_latency": 0,
            "hallucination_count": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "blocked_queries": 0,
        }
    
    async def process_query(self, query: str, model: str = None, temperature: float = 0.7, top_k: int = 5) -> dict:
        start_time = time.time()
        self.metrics["total_queries"] += 1
        
        try:
            # ===== GUARDRAILS =====
            # 1. Vérifier prompt injection et hors-sujet
            is_valid, reason_type, reason = self.guardrails.validate_input(query)
            if not is_valid:
                self.metrics["blocked_queries"] += 1
                return {
                    "answer": f"Requête bloquée ({reason_type}) : {reason}",
                    "sources": [],
                    "metrics": {"faithfulness": 0, "relevance": 0, "hallucination": 0},
                    "latency": time.time() - start_time,
                    "blocked": True,
                    "block_reason": f"{reason_type}: {reason}"
                }
            
            # 2. Vérifier données sensibles
            has_sensitive, types = self.guardrails.check_sensitive_data(query)
            if has_sensitive:
                self.metrics["blocked_queries"] += 1
                return {
                    "answer": f"Données sensibles détectées : {', '.join(types)}. Requête bloquée par sécurité.",
                    "sources": [],
                    "metrics": {"faithfulness": 0, "relevance": 0, "hallucination": 0},
                    "latency": time.time() - start_time,
                    "blocked": True,
                    "block_reason": f"sensitive_data: {', '.join(types)}"
                }
            
            # ===== MÉMOIRE =====
            # Ajouter la question à l'historique
            self.memory.add_user_message(query)
            
            # Récupérer l'historique pour le contexte
            history_context = self.memory.get_context_for_llm(last_n=4)
            
            # ===== RAG =====
            # 1. Génération embedding
            query_embedding = await asyncio.to_thread(self.embedder.generate_single, query)
            
            # 2. Recherche hybride
            context = await asyncio.to_thread(
                self.hybrid_search.search,
                query,
                query_embedding,
                top_k
            )
            
            # 3. Extraction contexte
            context_texts = [doc["text"] for doc in context]
            
            # 4. Génération réponse (avec historique intégré au prompt)
            template = self.prompts.get_template("rag").copy()
            
            # [OK] Intégrer l'historique dans le prompt user
            if history_context:
                template["user"] = history_context + "\n\n" + template["user"]
            
            response = await asyncio.to_thread(
                self.ollama.generate,
                query,
                context_texts,
                template,
                temperature=temperature
            )
            
            # 5. Ajouter la réponse à la mémoire
            self.memory.add_assistant_message(response, sources=context)
            
            # 6. Évaluation
            evaluation = await asyncio.to_thread(
                self.evaluator.evaluate,
                query,
                response,
                context_texts
            )
            
            # 7. Construction résultat
            result = {
                "answer": response,
                "sources": context,
                "metrics": evaluation,
                "latency": time.time() - start_time,
                "model": model or self.ollama.model_name,
                "timestamp": datetime.now().isoformat(),
                "blocked": False,
            }
            
            return result
            
        except GuardrailViolation as e:
            self.metrics["blocked_queries"] += 1
            return {
                "answer": str(e),
                "sources": [],
                "metrics": {"faithfulness": 0, "relevance": 0, "hallucination": 0},
                "latency": time.time() - start_time,
                "blocked": True,
                "block_reason": str(e)
            }
        except Exception as e:
            logger.error(f"Erreur traitement query: {e}")
            raise LLMError(f"Erreur traitement: {e}")
    
    async def change_model(self, model_name: str):
        """Change le modèle LLM"""
        try:
            self.ollama.change_model(model_name)
            self.cache = QueryCache()
            logger.info(f"Modèle changé vers {model_name}")
        except Exception as e:
            raise LLMError(f"Erreur changement modèle: {e}", model_name)
    
    async def list_models(self) -> List[str]:
        """Liste les modèles disponibles"""
        return self.ollama.list_models()
    
    async def get_metrics(self) -> dict:
        """Récupère les métriques"""
        total = self.metrics["total_queries"]
        avg_latency = self.metrics["total_latency"] / total if total > 0 else 0
        
        return {
            **self.metrics,
            "avg_latency": avg_latency,
            "cache_hit_rate": (
                self.metrics["cache_hits"] / (self.metrics["cache_hits"] + self.metrics["cache_misses"])
                if (self.metrics["cache_hits"] + self.metrics["cache_misses"]) > 0 else 0
            ),
            "hallucination_rate": (
                self.metrics["hallucination_count"] / total if total > 0 else 0
            )
        }
    
    async def evaluate_response(self, query: str, response: str) -> dict:
        """Évalue une réponse spécifique"""
        query_embedding = await asyncio.to_thread(self.embedder.generate_single, query)
        context = await asyncio.to_thread(
            self.hybrid_search.search,
            query,
            query_embedding,
            5
        )
        
        evaluation = await asyncio.to_thread(
            self.evaluator.evaluate,
            query,
            response,
            [doc["text"] for doc in context]
        )
        
        return evaluation
    
    def clear_memory(self):
        """Efface l'historique de la conversation"""
        self.memory.clear()
        logger.info("Mémoire conversationnelle effacée")

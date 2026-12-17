# src/evaluation/ragas_evaluator.py
# Evaluation RAGAS (version avec LLM)
import logging
from typing import Dict, List
import re

logger = logging.getLogger(__name__)


class RagasEvaluator:
    """
    Évaluation scientifique du RAG.
    Utilise le LLM (phi3) pour calculer les métriques.
    """
    
    def __init__(self, ollama_client=None):
        self.ollama = ollama_client
    
    def _ask_llm(self, prompt: str) -> str:
        """Pose une question au LLM pour l'évaluation"""
        if self.ollama is None:
            return ""
        
        try:
            response = self.ollama.client.generate(
                model=self.ollama.model_name,
                prompt=prompt,
                options={
                    "temperature": 0.0,
                    "num_predict": 128,
                    "num_ctx": 2048,
                }
            )
            return response["response"].strip()
        except Exception as e:
            logger.error(f"Erreur LLM: {e}")
            return ""
    
    def _parse_score(self, text: str) -> float:
        """Extrait un score (0-1) d'une réponse LLM"""
        matches = re.findall(r'0\.\d+|1\.0|0|1', text)
        if matches:
            try:
                score = float(matches[0])
                return max(0.0, min(1.0, score))
            except:
                pass
        return 0.5
    
    def evaluate_faithfulness(self, response: str, context: List[str]) -> float:
        """Fidélité : la réponse est-elle basée sur le contexte ?"""
        context_text = "\n".join(context)[:1500]
        
        prompt = f"""Tu es un évaluateur de RAG. Évalue la FIDÉLITÉ de la réponse par rapport au contexte.

CONTEXTE:
{context_text}

RÉPONSE:
{response}

Question: La réponse est-elle basée UNIQUEMENT sur le contexte fourni ? 
Réponds par un score entre 0.0 et 1.0.
- 1.0 = la réponse est entièrement basée sur le contexte
- 0.0 = la réponse invente des informations

Score (juste le nombre):"""
        
        response_text = self._ask_llm(prompt)
        return self._parse_score(response_text)
    
    def evaluate_relevance(self, question: str, response: str) -> float:
        """Pertinence : la réponse répond-elle à la question ?"""
        prompt = f"""Tu es un évaluateur strict. Note la PERTINENCE de la réponse.

    QUESTION: {question}
    RÉPONSE: {response}

    La réponse contient-elle l'information demandée dans la question ?
    - OUI, la réponse donne la bonne information → note 1.0
    - NON, la réponse est hors-sujet ou incomplète → note 0.0
    - PARTIELLEMENT, la réponse est partielle → note 0.5

    Réponds UNIQUEMENT par un nombre : 0.0, 0.5, ou 1.0

    Score:"""
        
        response_text = self._ask_llm(prompt)
        return self._parse_score(response_text)
    
    def evaluate_context_precision(self, question: str, context: List[str]) -> float:
        """Précision du contexte : les chunks sont-ils pertinents ?"""
        context_text = "\n---\n".join(context)[:1500]
        
        prompt = f"""Tu es un évaluateur de RAG. Évalue la PRÉCISION du contexte.

QUESTION: {question}

CONTEXTE:
{context_text}

Question: Les passages du contexte sont-ils pertinents pour répondre à la question ?
Réponds par un score entre 0.0 et 1.0.
- 1.0 = tous les passages sont pertinents
- 0.0 = aucun passage n'est pertinent

Score (juste le nombre):"""
        
        response_text = self._ask_llm(prompt)
        return self._parse_score(response_text)
    
    def evaluate(self, question: str, response: str, context: List[str]) -> Dict:
        """Évaluation complète d'une réponse RAG."""
        refusal_keywords = ["information non présente", "je ne sais pas", "je ne peux pas"]
        is_refusal = any(kw in response.lower() for kw in refusal_keywords)
        
        if is_refusal:
            return {
                "faithfulness": 1.0,
                "relevance": 1.0,
                "context_precision": 0.5,
                "hallucination": 0.0,
            }
        
        faithfulness = self.evaluate_faithfulness(response, context)
        relevance = self.evaluate_relevance(question, response)
        context_precision = self.evaluate_context_precision(question, context)
        
        hallucination = 1.0 - faithfulness
        
        return {
            "faithfulness": faithfulness,
            "relevance": relevance,
            "context_precision": context_precision,
            "hallucination": hallucination,
        }
    
    def batch_evaluate(self, qa_pairs: List[Dict]) -> Dict:
        """Évalue un batch de Q&A"""
        results = []
        for qa in qa_pairs:
            result = self.evaluate(
                qa.get("question", ""),
                qa.get("answer", ""),
                qa.get("context", [])
            )
            results.append(result)
        
        import numpy as np
        return {
            "mean_faithfulness": float(np.mean([r["faithfulness"] for r in results])),
            "mean_relevance": float(np.mean([r["relevance"] for r in results])),
            "mean_context_precision": float(np.mean([r["context_precision"] for r in results])),
            "hallucination_rate": float(np.mean([r["hallucination"] for r in results])),
        }

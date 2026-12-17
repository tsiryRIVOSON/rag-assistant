# src/evaluation/ragas_evaluator.py
import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


class RagasEvaluator:
    def __init__(self, ollama_client=None, judge_model: str = None):
        self.ollama = ollama_client
        # Modèle dédié au jugement (plus discipliné que phi3)
        self.judge_model = judge_model or (ollama_client.model_name if ollama_client else "phi3")

    def _ask_llm(self, prompt: str) -> str:
        if self.ollama is None:
            return ""
        try:
            response = self.ollama.client.generate(
                model=self.judge_model,
                prompt=prompt,
                options={
                    "temperature": 0.0,
                    "num_predict": 5,
                    "num_ctx": 1024,
                },
            )
            return response["response"].strip()
        except Exception as e:
            logger.error(f"Erreur LLM juge: {e}")
            return ""

    def _parse_score(self, text: str, context: str = "") -> float:
        """Parse un score 0-1 en évitant les confusions avec le contexte."""
        if not text:
            return 0.5

        # 1. Cherche un score explicite au format "0.X" ou "1.0"
        #    On exclut les nombres > 1 (ex: 48.3) qui sont des chiffres du contexte
        matches = re.findall(r"\b(0\.\d+|1\.0)\b", text)
        if matches:
            return float(matches[0])

        # 2. Cherche un entier 0 ou 1 SEUL (pas dans "48.3" ou "2025")
        matches = re.findall(r"(?:^|[\s:])([01])(?:$|[\s.,])", text)
        if matches:
            return float(matches[0])

        # 3. Fallback par mots-clés
        t = text.lower()
        if any(w in t for w in ["parfait", "totalement", "entièrement", "oui", "correct"]):
            return 1.0
        if any(w in t for w in ["partiellement", "moyen", "en partie", "partial"]):
            return 0.5
        if any(w in t for w in ["non", "pas", "inventé", "hallucin", "incorrect", "faux"]):
            return 0.0

        logger.warning(f"Juge illisible: {text!r} → fallback 0.5")
        return 0.5

    def evaluate_faithfulness(self, response: str, context: List[str]) -> float:
        # On tronque le contexte pour éviter que le LLM recopie les chiffres
        ctx = " ".join(context)[:600]
        prompt = (
            f"Contexte: {ctx}\n"
            f"Réponse: {response}\n\n"
            f"Question: La réponse est-elle basée sur le contexte ?\n"
            f"Réponds UNIQUEMENT par un chiffre entre 0.0 et 1.0.\n"
            f"Ne recopie PAS les chiffres du contexte.\n"
            f"Format attendu: 0.9\n"
            f"Note:"
        )
        raw = self._ask_llm(prompt)
        return self._parse_score(raw, ctx)

    def evaluate_relevance(self, question: str, response: str) -> float:
        prompt = (
            f"Question: {question}\n"
            f"Réponse: {response}\n\n"
            f"Question: La réponse répond-elle à la question ?\n"
            f"Réponds UNIQUEMENT par un chiffre entre 0.0 et 1.0.\n"
            f"Format attendu: 0.8\n"
            f"Note:"
        )
        raw = self._ask_llm(prompt)
        return self._parse_score(raw)

    def evaluate(self, question: str, response: str, context: List[str]) -> Dict:
        if "non présente" in response.lower() or "je ne sais pas" in response.lower():
            return {
                "faithfulness": 1.0,
                "relevance": 1.0,
                "context_precision": 0.5,
                "hallucination": 0.0,
            }

        faith = self.evaluate_faithfulness(response, context)
        relev = self.evaluate_relevance(question, response)

        return {
            "faithfulness": faith,
            "relevance": relev,
            "context_precision": 0.5,
            "hallucination": 1.0 - faith,
        }

    def batch_evaluate(self, qa_pairs: list) -> dict:
        """Évalue un lot de paires (question, answer, context)."""
        import numpy as np
        faiths, relevs, hallus = [], [], []
        for qa in qa_pairs:
            r = self.evaluate(
                qa.get("question", ""),
                qa.get("answer", ""),
                qa.get("context", [])
            )
            faiths.append(r["faithfulness"])
            relevs.append(r["relevance"])
            hallus.append(r["hallucination"])
        return {
            "mean_faithfulness": float(np.mean(faiths)) if faiths else 0.0,
            "mean_relevancy": float(np.mean(relevs)) if relevs else 0.0,
            "hallucination_rate": float(np.mean(hallus)) if hallus else 0.0,
            "std_faithfulness": float(np.std(faiths)) if faiths else 0.0,
            "faithfulness_scores": faiths,
            "relevancy_scores": relevs,
        }


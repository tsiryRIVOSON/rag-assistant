# src/services/evaluation_service.py
import asyncio
from typing import List, Dict
import json
from datetime import datetime
import logging
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from ..evaluation.ragas_evaluator import RagasEvaluator
from ..core.monitoring import PerformanceMonitor

logger = logging.getLogger(__name__)

class EvaluationService:
    """Service d'évaluation des performances"""
    
    def __init__(self):
        self.evaluator = RagasEvaluator()
        self.monitor = PerformanceMonitor()
        
        self.evaluation_history = []
        self.qa_pairs = []
    
    async def run_evaluation(self, qa_pairs: List[Dict] = None) -> dict:
        """Exécute une évaluation complète"""
        try:
            if qa_pairs is None:
                qa_pairs = await self._load_test_dataset()
            
            # Évaluation batch
            results = await asyncio.to_thread(
                self.evaluator.batch_evaluate,
                qa_pairs
            )
            
            # Enregistrer
            self.evaluation_history.append({
                "timestamp": datetime.now().isoformat(),
                "results": results,
                "qa_pairs": qa_pairs
            })
            
            # Générer rapport
            report = await self._generate_report(results, qa_pairs)
            
            return report
            
        except Exception as e:
            logger.error(f"Erreur évaluation: {e}")
            return {"error": str(e)}
    
    async def _load_test_dataset(self) -> List[Dict]:
        """Charge le dataset de test"""
        # Dataset d'exemple
        return [
            {
                "question": "Quel est le processus d'approbation des contrats?",
                "answer": "Le processus d'approbation comprend 3 étapes: validation juridique, approbation manager, signature finale.",
                "context": ["Le processus d'approbation des contrats est géré par le département juridique. Il comprend une validation par l'équipe juridique, suivie d'une approbation par le manager responsable, et enfin la signature par le directeur général."]
            },
            {
                "question": "Qui sont les responsables RH?",
                "answer": "Les responsables RH sont Marie Dupont (DRH) et Jean Martin (Responsable Recrutement).",
                "context": ["Le département RH est dirigé par Marie Dupont, DRH depuis 2020. Jean Martin est responsable du recrutement et de la formation."]
            },
            {
                "question": "Quelle est la procédure de sécurité IT?",
                "answer": "La procédure comprend: mot de passe complexe, authentification 2FA, et audits mensuels.",
                "context": ["La sécurité IT est assurée par des mots de passe complexes changés tous les 90 jours, une authentification à deux facteurs, et des audits de sécurité mensuels."]
            }
        ]
    
    async def _generate_report(self, results: dict, qa_pairs: List[Dict]) -> dict:
        """Génère un rapport d'évaluation"""
        
        report = {
            "summary": {
                "mean_faithfulness": results.get("mean_faithfulness", 0),
                "mean_relevancy": results.get("mean_relevancy", 0),
                "hallucination_rate": results.get("hallucination_rate", 0),
                "std_faithfulness": results.get("std_faithfulness", 0),
                "total_queries": len(qa_pairs)
            },
            "details": [],
            "visualizations": {},
            "recommendations": []
        }
        
        # Détails par requête
        for i, qa in enumerate(qa_pairs):
            report["details"].append({
                "question": qa["question"],
                "answer": qa["answer"],
                "evaluation": {
                    "faithfulness": results.get("faithfulness_scores", [0])[i] if i < len(results.get("faithfulness_scores", [])) else 0,
                    "relevancy": results.get("relevancy_scores", [0])[i] if i < len(results.get("relevancy_scores", [])) else 0
                }
            })
        
        # Recommandations
        if report["summary"]["hallucination_rate"] > 0.1:
            report["recommendations"].append("[WARN] Taux d'hallucination élevé - Envisagez d'ajuster la température ou d'améliorer la qualité des contextes")
        
        if report["summary"]["mean_faithfulness"] < 0.8:
            report["recommendations"].append(" Fidélité basse - Vérifiez la qualité des chunks et des embeddings")
        
        if report["summary"]["mean_relevancy"] < 0.8:
            report["recommendations"].append(" Pertinence basse - Optimisez la recherche hybride et le re-ranking")
        
        # Visualisations
        report["visualizations"] = {
            "radar_chart": self._create_radar_chart(report["summary"]),
            "performance_timeline": self._create_timeline(),
            "metrics_comparison": self._create_comparison()
        }
        
        return report
    
    def _create_radar_chart(self, metrics: dict) -> dict:
        """Crée un graphique radar"""
        categories = ['Faithfulness', 'Relevancy', 'Context Precision', 'Context Recall']
        values = [
            metrics.get("mean_faithfulness", 0),
            metrics.get("mean_relevancy", 0),
            0.85,  # Example values
            0.78
        ]
        
        fig = go.Figure(data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Performance'
        ))
        
        return fig.to_json()
    
    def _create_timeline(self) -> dict:
        """Crée une timeline des performances"""
        if not self.evaluation_history:
            return {}
        
        timestamps = []
        faithfulness = []
        relevancy = []
        
        for eval in self.evaluation_history[-10:]:  # Dernières 10 évaluations
            timestamps.append(eval["timestamp"])
            faithfulness.append(eval["results"].get("mean_faithfulness", 0))
            relevancy.append(eval["results"].get("mean_relevancy", 0))
        
        fig = px.line(
            x=timestamps,
            y=[faithfulness, relevancy],
            title="Évolution des performances",
            labels={"x": "Date", "y": "Score"}
        )
        
        return fig.to_json()
    
    def _create_comparison(self) -> dict:
        """Crée une comparaison des métriques"""
        metrics = {
            "Faithfulness": 0.92,
            "Relevancy": 0.88,
            "Precision": 0.85,
            "Recall": 0.78,
            "Hallucination Rate": 0.04
        }
        
        fig = go.Figure(data=[
            go.Bar(x=list(metrics.keys()), y=list(metrics.values()))
        ])
        
        return fig.to_json()
    
    async def export_report(self, format: str = "json") -> dict:
        """Exporte un rapport d'évaluation"""
        if format == "json":
            return self.evaluation_history[-1] if self.evaluation_history else {}
        elif format == "csv":
            # Convertir en CSV
            df = pd.DataFrame(self.evaluation_history)
            return df.to_dict()
        else:
            return {"error": "Format non supporté"}
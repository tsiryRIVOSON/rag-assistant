# src/core/monitoring.py
import psutil
import time
from datetime import datetime
import logging
import json
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)

class SystemMonitor:
    """Monitoring des ressources système"""
    
    @staticmethod
    def get_cpu_usage() -> float:
        """Récupère l'utilisation CPU"""
        return psutil.cpu_percent(interval=1)
    
    @staticmethod
    def get_memory_usage() -> dict:
        """Récupère l'utilisation mémoire"""
        memory = psutil.virtual_memory()
        return {
            "total": memory.total,
            "available": memory.available,
            "percent": memory.percent,
            "used": memory.used,
            "free": memory.free
        }
    
    @staticmethod
    def get_disk_usage(path: str = ".") -> dict:
        """Récupère l'utilisation disque"""
        disk = psutil.disk_usage(path)
        return {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        }
    
    @staticmethod
    def get_gpu_usage() -> dict:
        """Récupère l'utilisation GPU (si disponible)"""
        try:
            import GPUtil
            gpus = GPUtil.getGPUs()
            if gpus:
                gpu = gpus[0]
                return {
                    "name": gpu.name,
                    "load": gpu.load * 100,
                    "memory_used": gpu.memoryUsed,
                    "memory_total": gpu.memoryTotal,
                    "temperature": gpu.temperature
                }
        except:
            pass
        return {"available": False}
    
    @staticmethod
    def get_all_metrics() -> dict:
        """Récupère toutes les métriques système"""
        return {
            "timestamp": datetime.now().isoformat(),
            "cpu": SystemMonitor.get_cpu_usage(),
            "memory": SystemMonitor.get_memory_usage(),
            "disk": SystemMonitor.get_disk_usage(),
            "gpu": SystemMonitor.get_gpu_usage()
        }

class PerformanceMonitor:
    """Monitoring des performances RAG"""
    
    def __init__(self, log_dir: Path = Path("data/logs")):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.metrics = {
            "queries": [],
            "performance": [],
            "errors": []
        }
        
        self._setup_logging()
    
    def _setup_logging(self):
        """Configure le logging"""
        log_file = self.log_dir / "rag_performance.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def track_query(self, query: str, response: str, metrics: Dict[str, Any]):
        """Track une requête"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "query": query[:100] + "..." if len(query) > 100 else query,
            "response_length": len(response),
            "metrics": metrics
        }
        
        self.metrics["queries"].append(entry)
        
        # Log
        logger.info(f"Query: {entry['query']}")
        logger.info(f"Metrics: {metrics}")
        
        # Alertes
        if metrics.get('faithfulness', 1) < 0.7:
            logger.warning(f"[WARN] Fidélité basse: {metrics['faithfulness']}")
        if metrics.get('hallucination', 0) > 0.2:
            logger.warning(f"[WARN] Hallucination élevée: {metrics['hallucination']}")
        if metrics.get('latency', 0) > 5:
            logger.warning(f"[WARN] Latence élevée: {metrics['latency']}s")
    
    def track_performance(self, operation: str, duration: float, metadata: Dict = None):
        """Track une performance"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "duration": duration,
            "metadata": metadata or {}
        }
        
        self.metrics["performance"].append(entry)
        
        # Logging
        logger.info(f"Performance: {operation} - {duration:.2f}s")
        
        # Sauvegarder si besoin
        self._save_metrics()
    
    def track_error(self, error: Exception, context: Dict = None):
        """Track une erreur"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "error": str(error),
            "type": type(error).__name__,
            "context": context or {}
        }
        
        self.metrics["errors"].append(entry)
        logger.error(f"Erreur: {error}", exc_info=True)
    
    def _save_metrics(self):
        """Sauvegarde les métriques"""
        try:
            metrics_file = self.log_dir / "metrics.json"
            with open(metrics_file, 'w') as f:
                json.dump(self.metrics, f, indent=2)
        except Exception as e:
            logger.error(f"Erreur sauvegarde metrics: {e}")
    
    def get_stats(self) -> dict:
        """Récupère les statistiques"""
        total_queries = len(self.metrics["queries"])
        if total_queries == 0:
            return {"total_queries": 0}
        
        avg_faithfulness = sum(
            q["metrics"].get("faithfulness", 0) 
            for q in self.metrics["queries"]
        ) / total_queries
        
        avg_hallucination = sum(
            q["metrics"].get("hallucination", 0) 
            for q in self.metrics["queries"]
        ) / total_queries
        
        avg_latency = sum(
            q["metrics"].get("latency", 0) 
            for q in self.metrics["queries"]
        ) / total_queries
        
        return {
            "total_queries": total_queries,
            "avg_faithfulness": avg_faithfulness,
            "avg_hallucination": avg_hallucination,
            "avg_latency": avg_latency,
            "total_errors": len(self.metrics["errors"]),
            "total_performance_records": len(self.metrics["performance"]),
            "system_health": self._get_system_health()
        }
    
    def _get_system_health(self) -> str:
        """Vérifie la santé du système"""
        memory = SystemMonitor.get_memory_usage()
        
        if memory["percent"] > 90:
            return "[WARN] Critique - Mémoire saturée"
        elif memory["percent"] > 75:
            return "[WARN] Attention - Mémoire élevée"
        else:
            return "[OK] Bonne santé"
    
    def generate_report(self) -> dict:
        """Génère un rapport complet"""
        return {
            "summary": self.get_stats(),
            "recent_queries": self.metrics["queries"][-10:],
            "recent_performance": self.metrics["performance"][-10:],
            "recent_errors": self.metrics["errors"][-5:],
            "system_metrics": SystemMonitor.get_all_metrics(),
            "timestamp": datetime.now().isoformat()
        }
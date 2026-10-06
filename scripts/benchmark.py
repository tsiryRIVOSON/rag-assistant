# scripts/benchmark.py
import time
from src.core.evaluation import RagasEvaluator

class Benchmark:
    """Benchmarking des performances"""
    
    def __init__(self):
        self.evaluator = RagasEvaluator()
    
    def run_full_benchmark(self):
        """Exécute un benchmark complet"""
        
        results = {}
        
        # Test de latence
        start = time.time()
        response = self.query("What is the process?")
        latency = time.time() - start
        results['latency'] = latency
        
        # Test de qualité
        quality = self.evaluator.evaluate(
            "What is the process?",
            response,
            self.get_context()
        )
        results['quality'] = quality
        
        # Test de charge
        concurrent_queries = 10
        results['concurrent'] = self.test_concurrent(concurrent_queries)
        
        return results
    
    def test_concurrent(self, n_queries: int) -> Dict:
        """Test avec requêtes concurrentes"""
        import threading
        
        results = []
        threads = []
        
        def worker():
            start = time.time()
            response = self.query("Test query")
            results.append(time.time() - start)
        
        for _ in range(n_queries):
            t = threading.Thread(target=worker)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        return {
            'avg_latency': sum(results) / len(results),
            'max_latency': max(results),
            'min_latency': min(results)
        }
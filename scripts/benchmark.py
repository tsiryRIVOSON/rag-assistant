# scripts/benchmark.py
import time
import sys
import os
from typing import Dict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.services.rag_service import RAGService
import asyncio

class Benchmark:
    """Benchmarking des performances"""
    
    def __init__(self):
        # ✅ On utilise le vrai service RAG
        self.rag_service = RAGService()
    
    def run_full_benchmark(self):
        """Exécute un benchmark complet"""
        print("🚀 Démarrage du benchmark...")
        results = {}
        
        # Test de latence sur une question factice
        query_test = "Quel est le processus d'approbation ?"
        
        print("⏱️ Test de latence (1 requête)...")
        start = time.time()
        try:
            # ✅ Appel correct à la méthode asynchrone
            asyncio.run(self.rag_service.process_query(query_test))
            latency = time.time() - start
            results['latency'] = latency
            print(f"✅ Latence: {latency:.2f}s")
        except Exception as e:
            print(f"❌ Erreur de latence: {e}")
            results['latency'] = -1
        
        # Test de charge
        print("🏋️ Test de charge (5 requêtes concurrentes)...")
        results['concurrent'] = self.test_concurrent(5)
        
        return results
    
    def test_concurrent(self, n_queries: int) -> Dict:
        """Test avec requêtes concurrentes"""
        results = []
        threads = []
        
        def worker():
            start = time.time()
            try:
                asyncio.run(self.rag_service.process_query("Test query"))
                results.append(time.time() - start)
            except:
                pass
        
        import threading
        for _ in range(n_queries):
            t = threading.Thread(target=worker)
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        if not results:
            return {"error": "Aucune requête réussie"}
            
        return {
            'avg_latency': sum(results) / len(results),
            'max_latency': max(results),
            'min_latency': min(results)
        }

if __name__ == "__main__":
    benchmark = Benchmark()
    results = benchmark.run_full_benchmark()
    print("\n📊 Résultats finaux:")
    print(results)
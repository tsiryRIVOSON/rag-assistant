# scripts/benchmark_chunking.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.document_processor import DocumentProcessor
from src.core.chunking import IntelligentChunker
import time
from typing import List, Dict
import pandas as pd

class ChunkingBenchmark:
    """Benchmark des stratégies de chunking"""
    
    def __init__(self, document_path: str):
        self.doc_processor = DocumentProcessor()
        self.chunker = IntelligentChunker()
        self.document_path = document_path
        self.text = self._load_document()
    
    def _load_document(self) -> str:
        """Charge le document"""
        return self.doc_processor.extract_from_path(self.document_path)
    
    def test_chunk_sizes(self) -> List[Dict]:
        """Teste différentes tailles de chunks"""
        results = []
        chunk_sizes = [256, 512, 1024]
        overlaps = [0.1, 0.2]  # 10% et 20%
        
        for size in chunk_sizes:
            for overlap_pct in overlaps:
                overlap = int(size * overlap_pct)
                
                print(f"📊 Test: chunk_size={size}, overlap={overlap_pct*100}%")
                
                # Configurer le chunker
                self.chunker.max_chunk_size = size
                self.chunker.chunk_overlap = overlap
                
                # Mesurer le temps
                start = time.time()
                chunks = self.chunker.chunk_text(self.text, method="fixed")
                elapsed = time.time() - start
                
                # Statistiques
                avg_length = sum(len(c["text"]) for c in chunks) / len(chunks) if chunks else 0
                
                results.append({
                    "chunk_size": size,
                    "overlap_pct": overlap_pct,
                    "num_chunks": len(chunks),
                    "avg_chunk_length": avg_length,
                    "time_seconds": elapsed
                })
        
        return results
    
    def test_semantic_chunking(self) -> List[Dict]:
        """Teste le découpage sémantique"""
        results = []
        
        print("📊 Test: découpage sémantique")
        start = time.time()
        chunks = self.chunker.chunk_text(self.text, method="semantic")
        elapsed = time.time() - start
        
        results.append({
            "method": "semantic",
            "num_chunks": len(chunks),
            "avg_chunk_length": sum(len(c["text"]) for c in chunks) / len(chunks) if chunks else 0,
            "time_seconds": elapsed
        })
        
        return results
    
    def run_full_benchmark(self) -> pd.DataFrame:
        """Exécute le benchmark complet"""
        all_results = []
        
        # Test des tailles de chunks
        all_results.extend(self.test_chunk_sizes())
        
        # Test du découpage sémantique
        all_results.extend(self.test_semantic_chunking())
        
        return pd.DataFrame(all_results)

if __name__ == "__main__":
    # Chemin du document à tester (à modifier)
    document_path = "data/documents/sample_doc.pdf"
    
    if not os.path.exists(document_path):
        print(f"❌ Document non trouvé: {document_path}")
        print("Placez un PDF dans data/documents/ et réessayez.")
        sys.exit(1)
    
    benchmark = ChunkingBenchmark(document_path)
    results = benchmark.run_full_benchmark()
    
    print("\n📊 Résultats du benchmark:")
    print(results.to_string(index=False))
    
    # Sauvegarder les résultats
    results.to_csv("data/chunking_benchmark.csv", index=False)
    print("\n✅ Résultats sauvegardés dans data/chunking_benchmark.csv")
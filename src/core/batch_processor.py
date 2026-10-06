# src/core/batch_processor.py
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict

class BatchProcessor:
    """Traitement batch pour optimisation"""
    
    def __init__(self, max_workers: int = 4):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    def process_documents(self, documents: List[Dict]) -> List[Dict]:
        """Traite plusieurs documents en parallèle"""
        futures = []
        
        for doc in documents:
            future = self.executor.submit(self._process_single, doc)
            futures.append(future)
        
        results = [future.result() for future in futures]
        return results
    
    def _process_single(self, document: Dict) -> Dict:
        """Traite un document individuel"""
        # Logique de traitement
        return document
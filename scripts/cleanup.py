# scripts/cleanup.py
#!/usr/bin/env python3
"""Script de nettoyage et maintenance"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import shutil
from pathlib import Path
import logging
from datetime import datetime, timedelta
import filecmp

from src.config.settings import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CleanupManager:
    """Gestionnaire de nettoyage"""
    
    def __init__(self):
        self.data_dir = Config.DATA_DIR
        self.log_dir = Config.LOG_DIR
    
    def clean_temp_files(self):
        """Nettoie les fichiers temporaires"""
        temp_dirs = [
            self.data_dir / "cache",
            self.data_dir / "temp"
        ]
        
        for temp_dir in temp_dirs:
            if temp_dir.exists():
                for item in temp_dir.iterdir():
                    if item.is_file():
                        item.unlink()
                    elif item.is_dir():
                        shutil.rmtree(item)
                logger.info(f"✅ Nettoyé: {temp_dir}")
    
    def clean_old_logs(self, days: int = 30):
        """Nettoie les logs anciens"""
        cutoff = datetime.now() - timedelta(days=days)
        
        for log_file in self.log_dir.glob("*.log*"):
            mod_time = datetime.fromtimestamp(log_file.stat().st_mtime)
            if mod_time < cutoff:
                log_file.unlink()
                logger.info(f"✅ Supprimé: {log_file}")
    
    def deduplicate_documents(self):
        """Dédoublonne les documents"""
        docs_dir = self.data_dir / "documents" / "input"
        if not docs_dir.exists():
            return
        
        files = list(docs_dir.glob("*.*"))
        duplicates = []
        
        for i, file1 in enumerate(files):
            for file2 in files[i+1:]:
                if filecmp.cmp(file1, file2, shallow=False):
                    duplicates.append((file1, file2))
        
        for dup in duplicates:
            # Supprimer le doublon
            dup[1].unlink()
            logger.info(f"✅ Doublon supprimé: {dup[1]}")
    
    def optimize_vector_store(self):
        """Optimise la base vectorielle"""
        from src.retrieval.vector_store import VectorStore
        
        store = VectorStore()
        store.optimize()
        logger.info("✅ Base vectorielle optimisée")
    
    def run_all(self):
        """Exécute tous les nettoyages"""
        logger.info("🚀 Démarrage nettoyage complet")
        
        self.clean_temp_files()
        self.clean_old_logs()
        self.deduplicate_documents()
        self.optimize_vector_store()
        
        logger.info("✅ Nettoyage complet terminé")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Nettoyage et maintenance")
    parser.add_argument("--all", action="store_true", help="Exécuter tout")
    parser.add_argument("--temp", action="store_true", help="Nettoyer fichiers temporaires")
    parser.add_argument("--logs", type=int, help="Nettoyer logs plus vieux que N jours")
    parser.add_argument("--dedup", action="store_true", help="Dédoublonner documents")
    parser.add_argument("--optimize", action="store_true", help="Optimiser base vectorielle")
    
    args = parser.parse_args()
    
    manager = CleanupManager()
    
    if args.all:
        manager.run_all()
    else:
        if args.temp:
            manager.clean_temp_files()
        if args.logs:
            manager.clean_old_logs(args.logs)
        if args.dedup:
            manager.deduplicate_documents()
        if args.optimize:
            manager.optimize_vector_store()
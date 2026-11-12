# scripts/migrate_db.py
#!/usr/bin/env python3
"""Script de migration de la base de données"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config.settings import Config
from src.retrieval.vector_store import VectorStore
from src.core.document_processor import DocumentProcessor
import logging
from pathlib import Path
from datetime import datetime 

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseMigrator:
    """Migrateur de base de données"""
    
    def __init__(self):
        self.vector_store = VectorStore()
        self.doc_processor = DocumentProcessor()
        self.migrations = []
    
    def run_migration(self, version: str = None):
        """Exécute une migration"""
        if version:
            logger.info(f"Exécution migration vers version {version}")
            self._execute_migration(version)
        else:
            logger.info("Exécution toutes les migrations")
            self._run_all_migrations()
    
    def _execute_migration(self, version: str):
        """Exécute une migration spécifique"""
        if version == "v1_to_v2":
            self._migrate_v1_to_v2()
        elif version == "v2_to_v3":
            self._migrate_v2_to_v3()
        else:
            logger.error(f"Version {version} inconnue")
    
    def _run_all_migrations(self):
        """Exécute toutes les migrations"""
        self._migrate_v1_to_v2()
        self._migrate_v2_to_v3()
    
    def _migrate_v1_to_v2(self):
        """Migration v1 vers v2 - Ajout métadonnées"""
        logger.info("Migration v1 → v2: Ajout métadonnées")
        # Implémentation migration
        # ...
    
    def _migrate_v2_to_v3(self):
        """Migration v2 vers v3 - Optimisation index"""
        logger.info("Migration v2 → v3: Optimisation index")
        # Implémentation migration
        # ...
    
    def backup_database(self):
        """Sauvegarde la base de données"""
        backup_path = Config.DATA_DIR / "backups" / f"db_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path.mkdir(parents=True, exist_ok=True)
        
        # Sauvegarder la base vectorielle
        import shutil
        if (Config.VECTOR_STORE_PATH / "chroma").exists():
            shutil.copytree(
                Config.VECTOR_STORE_PATH / "chroma",
                backup_path / "chroma"
            )
        
        logger.info(f"✅ Sauvegarde créée: {backup_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Migration base de données")
    parser.add_argument("--version", help="Version cible")
    parser.add_argument("--backup", action="store_true", help="Créer une sauvegarde")
    
    args = parser.parse_args()
    
    migrator = DatabaseMigrator()
    
    if args.backup:
        migrator.backup_database()
    else:
        migrator.run_migration(args.version)
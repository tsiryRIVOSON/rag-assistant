# scripts/backup.py
#!/usr/bin/env python3
"""Script de sauvegarde complète"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import shutil
from pathlib import Path
from datetime import datetime
import zipfile
import logging
import json

from src.config.settings import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BackupManager:
    """Gestionnaire de sauvegardes"""
    
    def __init__(self):
        self.backup_root = Config.DATA_DIR / "backups"
        self.backup_root.mkdir(parents=True, exist_ok=True)
    
    def create_backup(self, name: str = None) -> Path:
        """Crée une sauvegarde complète"""
        if name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"backup_{timestamp}"
        
        backup_dir = self.backup_root / name
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Création sauvegarde: {backup_dir}")
        
        # Sauvegarder base vectorielle
        if (Config.VECTOR_STORE_PATH / "chroma").exists():
            shutil.copytree(
                Config.VECTOR_STORE_PATH / "chroma",
                backup_dir / "vector_store"
            )
            logger.info("✅ Base vectorielle sauvegardée")
        
        # Sauvegarder configurations
        configs = Config.BASE_DIR / "config"
        shutil.copytree(configs, backup_dir / "config")
        logger.info("✅ Configuration sauvegardée")
        
        # Sauvegarder documents
        docs = Config.DATA_DIR / "documents"
        if docs.exists():
            shutil.copytree(docs, backup_dir / "documents")
            logger.info("✅ Documents sauvegardés")
        
        # Sauvegarder métadonnées
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "components": ["vector_store", "config", "documents"]
        }
        
        with open(backup_dir / "metadata.json", 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"✅ Sauvegarde complète: {backup_dir}")
        return backup_dir
    
    def restore_backup(self, backup_name: str):
        """Restaure une sauvegarde"""
        backup_dir = self.backup_root / backup_name
        
        if not backup_dir.exists():
            raise FileNotFoundError(f"Sauvegarde {backup_name} non trouvée")
        
        logger.info(f"Restauration: {backup_dir}")
        
        # Restaurer base vectorielle
        vector_store_backup = backup_dir / "vector_store"
        if vector_store_backup.exists():
            if (Config.VECTOR_STORE_PATH / "chroma").exists():
                shutil.rmtree(Config.VECTOR_STORE_PATH / "chroma")
            shutil.copytree(vector_store_backup, Config.VECTOR_STORE_PATH / "chroma")
            logger.info("✅ Base vectorielle restaurée")
        
        # Restaurer configurations
        config_backup = backup_dir / "config"
        if config_backup.exists():
            shutil.copytree(config_backup, Config.BASE_DIR / "config", dirs_exist_ok=True)
            logger.info("✅ Configuration restaurée")
        
        # Restaurer documents
        docs_backup = backup_dir / "documents"
        if docs_backup.exists():
            docs_dir = Config.DATA_DIR / "documents"
            shutil.copytree(docs_backup, docs_dir, dirs_exist_ok=True)
            logger.info("✅ Documents restaurés")
        
        logger.info("✅ Restauration complète")
    
    def list_backups(self) -> list:
        """Liste les sauvegardes disponibles"""
        backups = []
        for item in self.backup_root.iterdir():
            if item.is_dir():
                metadata_file = item / "metadata.json"
                if metadata_file.exists():
                    with open(metadata_file, 'r') as f:
                        metadata = json.load(f)
                    backups.append({
                        "name": item.name,
                        "timestamp": metadata.get("timestamp"),
                        "components": metadata.get("components", [])
                    })
                else:
                    backups.append({
                        "name": item.name,
                        "timestamp": datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                        "components": ["unknown"]
                    })
        
        return sorted(backups, key=lambda x: x["timestamp"], reverse=True)
    
    def delete_backup(self, backup_name: str):
        """Supprime une sauvegarde"""
        backup_dir = self.backup_root / backup_name
        if backup_dir.exists():
            shutil.rmtree(backup_dir)
            logger.info(f"✅ Sauvegarde {backup_name} supprimée")
        else:
            logger.error(f"Sauvegarde {backup_name} non trouvée")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Gestionnaire de sauvegardes")
    parser.add_argument("--create", help="Créer une sauvegarde (nom optionnel)")
    parser.add_argument("--restore", help="Restaurer une sauvegarde")
    parser.add_argument("--list", action="store_true", help="Lister les sauvegardes")
    parser.add_argument("--delete", help="Supprimer une sauvegarde")
    
    args = parser.parse_args()
    
    manager = BackupManager()
    
    if args.create:
        manager.create_backup(args.create or None)
    elif args.restore:
        manager.restore_backup(args.restore)
    elif args.list:
        backups = manager.list_backups()
        for backup in backups:
            print(f"📁 {backup['name']} - {backup['timestamp']}")
            print(f"   Components: {', '.join(backup['components'])}")
    elif args.delete:
        manager.delete_backup(args.delete)
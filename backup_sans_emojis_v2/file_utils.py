# src/utils/file_utils.py
import os
import shutil
from pathlib import Path
from typing import List, Optional
import hashlib
import json
from datetime import datetime

class FileUtils:
    """Utilitaires pour la gestion des fichiers"""
    
    @staticmethod
    def ensure_dir(path: Path) -> Path:
        """Crée un répertoire s'il n'existe pas"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def list_files(directory: Path, extension: str = None) -> List[Path]:
        """Liste les fichiers d'un répertoire"""
        directory = Path(directory)
        if extension:
            return list(directory.glob(f"*.{extension}"))
        return list(directory.glob("*"))
    
    @staticmethod
    def get_file_hash(filepath: Path) -> str:
        """Calcule le hash d'un fichier"""
        hasher = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    @staticmethod
    def get_file_metadata(filepath: Path) -> dict:
        """Récupère les métadonnées d'un fichier"""
        stats = filepath.stat()
        return {
            'name': filepath.name,
            'size': stats.st_size,
            'created': datetime.fromtimestamp(stats.st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(stats.st_mtime).isoformat(),
            'hash': FileUtils.get_file_hash(filepath)
        }
    
    @staticmethod
    def copy_with_metadata(src: Path, dst: Path) -> Path:
        """Copie un fichier en préservant les métadonnées"""
        shutil.copy2(src, dst)
        return dst
    
    @staticmethod
    def safe_delete(filepath: Path) -> bool:
        """Supprime un fichier avec vérification"""
        try:
            if filepath.exists():
                filepath.unlink()
                return True
        except Exception as e:
            print(f"Erreur suppression {filepath}: {e}")
        return False
    
    @staticmethod
    def read_json(filepath: Path) -> dict:
        """Lit un fichier JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def write_json(filepath: Path, data: dict):
        """Écrit un fichier JSON"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
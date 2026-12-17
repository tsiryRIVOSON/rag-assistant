# tests_sprints/sprint6/cleanup.py
# Sprint 6 - T3 : Nettoyage du code
import os
import shutil

# Dossiers à supprimer
TO_DELETE = [
    "backup_emojis",
    "src_backup_emojis",
    "__pycache__",
    ".pytest_cache",
]

print("Nettoyage...")
for folder in TO_DELETE:
    if os.path.exists(folder):
        shutil.rmtree(folder)
        print(f"  [OK] Supprime : {folder}")

# Fichiers à supprimer
FILES_TO_DELETE = [
    "test_extract.py",
    "test_ollama_rag.py",
    "app_test.py",
    "check_base.py",
    "check_benchmark.py",
    "index_rapport.py",
    "streamlit_errors.log",
    "streamlit_debug.log",
    "streamlit_stderr.log",
]

for file in FILES_TO_DELETE:
    if os.path.exists(file):
        os.remove(file)
        print(f"  [OK] Supprime : {file}")

print("\nNettoyage termine.")

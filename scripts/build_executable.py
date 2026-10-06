# scripts/build_executable.py
import PyInstaller.__main__
import os
import sys

def build_windows_exe():
    """Construit l'exécutable Windows"""
    
    PyInstaller.__main__.run([
        'src/ui/app.py',
        '--onefile',
        '--windowed',
        '--name=RAG_Assistant',
        '--icon=assets/icon.ico',
        '--add-data=src/ui/styles.css;.',
        '--hidden-import=pypdf',
        '--hidden-import=sentence_transformers',
        '--hidden-import=chromadb',
        '--hidden-import=streamlit',
        '--hidden-import=ollama',
        '--collect-all=streamlit',
        '--collect-all=st_components',
        '--noconfirm'
    ])
    
    print("✅ Exécutable Windows créé: dist/RAG_Assistant.exe")

if __name__ == "__main__":
    build_windows_exe()
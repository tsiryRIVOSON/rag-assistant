# scripts/bundle_with_model.py
#!/usr/bin/env python3
"""
Script pour créer un exécutable avec le modèle pré-téléchargé
Cette approche inclut le modèle dans le package
"""

import os
import shutil
from pathlib import Path
import subprocess

def bundle_model_with_exe():
    """Bundle le modèle avec l'exécutable"""
    
    print("📦 Bundling du modèle avec l'exécutable...")
    
    # 1. Télécharger le modèle en avance
    model_name = "llama3"
    print(f"📥 Téléchargement de {model_name}...")
    subprocess.run(["ollama", "pull", model_name])
    
    # 2. Créer le dossier des modèles
    bundle_dir = Path("bundle/models")
    bundle_dir.mkdir(parents=True, exist_ok=True)
    
    # 3. Copier le modèle
    model_path = Path.home() / ".ollama" / "models"
    if model_path.exists():
        shutil.copytree(model_path, bundle_dir / "models")
        print(f"✅ Modèle copié dans {bundle_dir}")
    
    # 4. Créer le script de lancement
    with open(bundle_dir / "start.sh", "w") as f:
        f.write("""#!/bin/bash
# Démarrer Ollama avec le modèle bundle
export OLLAMA_MODELS=$(pwd)/models
ollama serve &
sleep 2
ollama run llama3
""")
    
    # 5. Créer l'exécutable avec PyInstaller incluant le modèle
    os.environ["PYINSTALLER_BUNDLE"] = "true"
    subprocess.run([
        "pyinstaller",
        "--onefile",
        "--name", "RAG_Assistant_Bundle",
        "--add-data", f"{bundle_dir}:models",
        "src/ui/app.py"
    ])
    
    print("✅ Exécutable avec modèle créé!")

if __name__ == "__main__":
    bundle_model_with_exe()
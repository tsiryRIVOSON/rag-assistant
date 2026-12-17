# src/main.py (point d'entrée)
import sys
import os
import subprocess
import platform
from pathlib import Path

def ensure_ollama():
    """Vérifie et installe Ollama"""
    try:
        subprocess.run(["ollama", "--version"], 
                      capture_output=True, check=True)
        print("[OK] Ollama déjà installé")
    except:
        print("[CFG] Installation d'Ollama...")
        install_ollama()
    
    ensure_model()

def install_ollama():
    """Installe Ollama selon l'OS"""
    system = platform.system().lower()
    
    if system == "windows":
        print("Téléchargement Ollama pour Windows...")
        import urllib.request
        url = "https://ollama.ai/download/OllamaSetup.exe"
        installer = Path.home() / "Downloads" / "OllamaSetup.exe"
        urllib.request.urlretrieve(url, installer)
        
        print("Installation (silencieuse)...")
        subprocess.run([str(installer), "/S"], check=True)
        
    elif system == "linux":
        print("Installation via script...")
        subprocess.run("curl -fsSL https://ollama.ai/install.sh | sh", 
                      shell=True, check=True)
    
    print("[OK] Ollama installé!")

def ensure_model(model_name="llama3"):
    """Vérifie et télécharge le modèle"""
    print(f"Vérification du modèle {model_name}...")
    
    result = subprocess.run(["ollama", "list"], 
                           capture_output=True, text=True)
    
    if model_name not in result.stdout:
        print(f"[DL] Téléchargement de {model_name} (5-10 min)...")
        subprocess.run(["ollama", "pull", model_name], check=True)
        print(f"[OK] Modèle {model_name} téléchargé!")
    else:
        print(f"[OK] Modèle {model_name} déjà présent")

def main():
    # Démarrage
    print("[RUN] RAG Assistant - Initialisation...")
    ensure_ollama()
    
    # Lancer l'interface
    os.system("streamlit run src/ui/app.py")

if __name__ == "__main__":
    main()

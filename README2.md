@'
# RAG Assistant

Assistant RAG (Retrieval-Augmented Generation) - Streamlit + ChromaDB + Ollama/phi3.

## Pre-requis

- **Python 3.12** (PAS 3.13, PAS 3.14 — incompatibles avec torch/faiss)
- **Ollama** installe avec le modele phi3 : `ollama pull phi3`
- **PowerShell** autorise a executer des scripts

## Installation (une seule fois)

```powershell
# 1. Autoriser les scripts
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned

# 2. Creer le venv
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Installer les dependances EXACTES (versions figees)
pip install -r requirements.frozen.txt

# 4. Telecharger les donnees NLTK
python setup_nltk.py

# 5. Lancer
streamlit run src/ui/app.py
# scripts/setup_ollama.ps1

Write-Host "🚀 Installation de RAG Assistant..." -ForegroundColor Green

# Installation Ollama
Invoke-WebRequest -Uri https://ollama.ai/download/OllamaSetup.exe -OutFile OllamaSetup.exe
Start-Process -Wait -FilePath .\OllamaSetup.exe

# Téléchargement modèles
ollama pull llama3
ollama pull mistral
ollama pull qwen

# Création environnement virtuel
python -m venv venv
.\venv\Scripts\activate

# Installation dépendances
pip install -r requirements.txt

# Lancement
streamlit run src/ui/app.py

Write-Host "✅ Installation terminée!" -ForegroundColor Green
#!/bin/bash
# scripts/build_linux.sh

# Build avec PyInstaller
pip install pyinstaller
pyinstaller \
    --onefile \
    --name RAG_Assistant \
    --add-data "src/ui/styles.css:." \
    --hidden-import pypdf \
    --hidden-import sentence_transformers \
    --hidden-import chromadb \
    --hidden-import streamlit \
    src/ui/app.py

# Créer un .desktop pour l'application
cat > RAG_Assistant.desktop << EOF
[Desktop Entry]
Name=RAG Assistant
Comment=Assistant RAG Intelligent
Exec=$(pwd)/dist/RAG_Assistant
Icon=$(pwd)/assets/icon.png
Terminal=false
Type=Application
Categories=Office;Utility;
EOF

# Rendre exécutable
chmod +x dist/RAG_Assistant
chmod +x RAG_Assistant.desktop

echo "✅ Exécutable Linux créé: dist/RAG_Assistant"
echo "✅ Fichier .desktop créé: RAG_Assistant.desktop"
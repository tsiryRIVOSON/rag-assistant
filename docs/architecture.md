# Architecture du RAG Assistant

## Vue d'ensemble
Le RAG Assistant est un système de Retrieval-Augmented Generation conçu pour l'analyse documentaire d'entreprise.

## Composants principaux

### 1. Couche de présentation (UI)
- **Streamlit**: Interface utilisateur Windows 11
- **FastAPI**: API REST pour intégrations
- **WebSocket**: Streaming en temps réel

### 2. Couche de traitement (Core)
- **DocumentProcessor**: Extraction et traitement des documents
- **IntelligentChunker**: Découpage sémantique des textes
- **EmbeddingGenerator**: Génération d'embeddings vectoriels

### 3. Couche de retrieval
- **VectorStore**: Stockage vectoriel (ChromaDB/Qdrant)
- **HybridSearch**: Recherche dense + BM25
- **Reranking**: Réordonnancement des résultats

### 4. Couche LLM
- **OllamaClient**: Interface avec les modèles locaux
- **PromptTemplates**: Templates de prompts optimisés
- **Guardrails**: Sécurité et filtrage

### 5. Couche d'évaluation
- **RagasEvaluator**: Évaluation scientifique
- **Metrics**: Métriques de performance

## Flux de données

1. Document → Extraction → Chunking → Embeddings → VectorStore
2. Query → Embedding → HybridSearch → Context
3. Context + Query → LLM → Response → Evaluation

## Technologies utilisées

- Python 3.10+
- Streamlit (UI)
- FastAPI (API)
- Chromadb/Qdrant (Vector DB)
- Ollama (LLM local)
- Ragas (Évaluation)
- Docker (Déploiement)
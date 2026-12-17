# Assistant RAG Local pour l'Analyse Documentaire

## Table des matières

1. Introduction
2. État de l'art
3. Architecture du système
4. Sprint 1 : Setup & Environnement
5. Sprint 2 : Chunking & Pipeline Vectoriel
6. Sprint 3 : Prompt Engineering & Anti-Hallucination
7. Sprint 4 : Guardrails & Mémoire
8. Sprint 5 : Framework d'Évaluation
9. Sprint 6 : Optimisations & Benchmarks
10. Conclusion
11. Annexes

---

## 1. Introduction

### 1.1 Contexte
Les entreprises disposent d'une quantité croissante de documents mais peinent à en extraire rapidement l'information pertinente.

### 1.2 Problématique
Comment concevoir un assistant documentaire local, fiable et traçable ?

### 1.3 Objectifs
- Développer un pipeline RAG complet
- Utiliser des modèles locaux (Ollama)
- Garantir la traçabilité des réponses
- Refuser les questions hors-sujet
- Évaluer objectivement les performances

---

## 2. État de l'art

### 2.1 Le RAG
Le RAG combine la recherche d'information et la génération de texte.

### 2.2 Les LLM locaux
- Ollama (phi3, qwen, llama3)
- Avantages : confidentialité, pas de coût API
- Inconvénients : qualité inférieure aux modèles cloud

### 2.3 Les embeddings
- all-MiniLM-L6-v2 (384 dimensions)

### 2.4 Les métriques d'évaluation
- Faithfulness (fidélité)
- Answer Relevance (pertinence)
- Context Precision (précision du contexte)

---

## 3. Architecture du système

### 3.1 Vue d'ensemble

PDF -> Extraction -> Chunking -> Embeddings -> FAISS
Question -> Embedding -> Recherche FAISS -> Contexte -> LLM -> Reponse

### 3.2 Composants

| Composant | Role | Technologie |
|---|---|---|
| Extraction PDF | Lire le texte | pypdf |
| Chunking | Decouper en morceaux | IntelligentChunker |
| Embeddings | Vectoriser le texte | all-MiniLM-L6-v2 |
| Base vectorielle | Stocker les vecteurs | FAISS |
| LLM | Generer les reponses | Ollama (phi3) |
| Guardrails | Filtrer les requetes | Regex |
| Evaluation | Mesurer la qualite | Calcul maison |
| Interface | Interface utilisateur | Streamlit |
| API | Acces programmatique | FastAPI |

---

## 4. Sprint 1 : Setup & Environnement

### 4.1 Objectifs
- Installer Ollama et Python 3.12
- Creer le venv et les dependances
- Extraire le texte d'un PDF
- Envoyer le texte a Ollama

### 4.2 Realisations
- Ollama installe (phi3, qwen:0.5b)
- Python 3.12 + venv
- Script test_extract.py (PDF -> texte)
- Script test_ollama_rag.py (PDF -> Ollama -> reponse)

### 4.3 Preuves
- Captures : captures/sprint1/
- Scripts : tests_sprints/sprint1/

---

## 5. Sprint 2 : Chunking & Pipeline Vectoriel

### 5.1 Objectifs
- Tester plusieurs tailles de chunks (256, 512, 1024)
- Installer FAISS
- Generer des embeddings
- Recherche par similarite cosine

### 5.2 Resultats
- chunk_size=512 optimal (7 chunks, 454 car.)
- FAISS installe
- all-MiniLM-L6-v2 (384 dim.)
- Recherche cosine (top 3 chunks)

### 5.3 Preuves
- Captures : captures/sprint2/
- Scripts : tests_sprints/sprint2/

---

## 6. Sprint 3 : Prompt Engineering & Anti-Hallucination

### 6.1 Objectifs
- Prompt RAG strict
- Refus si information absente
- Citations des sources

### 6.2 Resultats
- Prompt strict (regles explicites)
- Seuil de pertinence 0.45
- Citations (document, page, extrait)
- Refus des questions hors-sujet

### 6.3 Preuves
- Captures : captures/sprint3/
- Scripts : tests_sprints/sprint3/

---

## 7. Sprint 4 : Guardrails & Memoire

### 7.1 Objectifs
- Filtrer les requetes (prompt injection, donnees sensibles, hors-sujet)
- Memoire conversationnelle

### 7.2 Resultats
- 12/12 guardrails valides
- Memoire (questions de suivi)
- Interface Streamlit avec guardrails actifs

### 7.3 Preuves
- Captures : captures/sprint4/
- Scripts : tests_sprints/sprint4/

---

## 8. Sprint 5 : Framework d'Evaluation

### 8.1 Objectifs
- Benchmark de 41 questions
- Calcul des metriques

### 8.2 Resultats
- Fidelite : 85.85%
- Pertinence : 85.37%
- Hallucination : 14.15%
- Precision contexte : 66.59%

### 8.3 Preuves
- Benchmark : data/benchmark_ragas.json
- Resultats : data/benchmark_results.json
- Rapport : data/rapport_evaluation_sprint5.pdf

---

## 9. Sprint 6 : Optimisations & Benchmarks

### 9.1 Hyperparametres optimaux
- chunk_size = 1024
- k = 3
- temperature = 0.1
- Temps : 19.8s
- Fidelite : 100%
- Pertinence : 100%

### 9.2 Temps de reponse

| Etape | Temps |
|---|---|
| Embedding | 67.6s (1er appel) |
| Recherche FAISS | 0 ms |
| Generation LLM | 113.2s |
| TOTAL | 180.8s |

### 9.3 API Swagger
- URL : http://localhost:8000/docs

### 9.4 Nettoyage
- 5 fichiers supprimes

### 9.5 Preuves
- Captures : captures/sprint6/
- Scripts : tests_sprints/sprint6/

---

## 10. Conclusion

### 10.1 Bilan
- Pipeline RAG complet et fonctionnel
- Interface Streamlit professionnelle
- Guardrails et memoire
- Evaluation objective (85% de reussite)

### 10.2 Limites
- Temps de reponse (156s par question)
- Precision du contexte (66.59%)
- Modele phi3 (limite en francais)

### 10.3 Perspectives
- Utiliser un modele plus grand (qwen 7B)
- Ameliorer le chunking (semantique)
- Ajouter un re-ranking
- Deployer en production (Docker)

---

## 11. Annexes

### 11.1 Captures d'ecran
- Sprint 1 a 6 : captures/

### 11.2 Code source
- src/ : code de l'application
- tests_sprints/ : scripts de test

### 11.3 Donnees
- data/benchmark_ragas.json : 41 questions
- data/benchmark_results.json : resultats
- data/rapport_evaluation_sprint5.pdf : rapport

### 11.4 Bibliographie
- Lewis et al. (2020) : RAG
- Es et al. (2023) : RAGAS
- Ollama documentation
- FAISS documentation

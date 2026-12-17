# Sprint 1 : Setup & Environnement Local

## 📋 Tâches validées

| # | Tâche | Statut | Preuve |
|---|---|---|---|
| 1 | Ollama installé en natif | ✅ | `ollama --version` fonctionne |
| 2 | Test LLM via terminal | ✅ | `ollama run qwen "Bonjour"` → 14,6s |
| 3 | venv + dépendances | ✅ | `pip list` montre langchain, ollama, pypdf, faiss |
| 4 | Script PDF → texte | ✅ | `test_extract.py` → 2 870 caractères extraits |
| 5 | PDF → Ollama → réponse | ✅ | `test_ollama_rag.py` → réponse générée |

## 📸 Captures d'écran

Place les captures dans `captures/sprint1/` :

- `01_ollama_version.png` : sortie de `ollama --version`
- `02_ollama_run.png` : sortie de `ollama run qwen "Bonjour"`
- `03_pip_list.png` : sortie de `pip list` (dépendances installées)
- `04_test_extract.png` : sortie de `python test_extract.py`
- `05_test_ollama_rag.png` : sortie de `python test_ollama_rag.py`

## 🛠️ Scripts de test

- `tests_sprints/sprint1/test_extract.py` : extraction PDF
- `tests_sprints/sprint1/test_ollama_rag.py` : PDF → Ollama → réponse

## 📝 Notes

- Modèle utilisé pour les tests : `qwen:0.5b` (500 Mo, 2-5s de réponse)
- Modèle pour la production : `qwen` (7B, 15-30s de réponse)
- Base vectorielle : FAISS (remplace ChromaDB, plus stable sur Windows)

## 🎯 Validation

**Sprint 1 : 5/5 tâches validées.** ✅

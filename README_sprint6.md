# Sprint 6 : Optimisations & Finalisation

## Resultats du benchmark des hyperparametres

| Configuration optimale | Valeur |
|---|---|
| chunk_size | 1024 |
| k | 3 |
| temperature | 0.1 |
| Temps moyen | 19.8s |
| Fidelite | 100% |
| Pertinence | 100% |

## Mesure des temps de reponse

| Etape | Temps | % |
|---|---|---|
| Embedding | 67.6s (1er appel) | 37.4% |
| Recherche FAISS | 0 ms | 0.0% |
| Generation LLM | 113.2s | 62.6% |
| TOTAL | 180.8s | 100% |

## Taches validees

| # | Tache | Statut |
|---|---|---|
| T1 | Optimiser les hyperparametres | OK |
| T2 | Mesurer les temps de reponse | OK |
| T3 | Nettoyer le code | OK (5 fichiers supprimes) |
| T4 | Documenter l'API (Swagger) | OK |
| T5 | Rediger le memoire | A faire |

## Conclusion

Sprint 6 valide a 80% (T5 reste a faire).

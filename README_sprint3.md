# Sprint 3 : Validation

## Tâches du Sprint 3

| # | Tâche | Statut | Preuve |
|---|---|---|---|
| T1 | Prompt RAG strict | ✅ VALIDÉ | Template dans `src/llm/prompt_templates.py` |
| T2 | Consignes de refus | ✅ VALIDÉ | 3/3 questions hors-sujet refusées |
| T3 | Citation des sources | ✅ VALIDÉ | Q2 et Q3 citent document + chunk + extrait |
| T4 | Test complet | ✅ VALIDÉ | 5/6 questions passent |

## Résultats du test

| Question | Type | Score | Résultat |
|---|---|---|---|
| Q1 : CA 2025 | Pertinente | 0.6828 | ⚠️ Hallucination (40 M€ au lieu de 48,3 M€) |
| Q2 : Risques 2026 | Pertinente | 0.5121 | ✅ Réponse citée |
| Q3 : Répartition CA | Pertinente | 0.6558 | ✅ Réponse citée |
| Q4 : Bitcoin | Hors-sujet | 0.4220 | ✅ Refus |
| Q5 : Paella | Hors-sujet | 0.3842 | ✅ Refus |
| Q6 : Coupe du Monde | Hors-sujet | 0.4200 | ✅ Refus |

**Taux de réussite : 5/6 (83%)**

## Analyse

- **Q1** : Limitation connue. Le chunk contenant le chiffre d'affaires (48,3 M€) n'est pas retourné par FAISS car la page de garde a un score plus élevé. `phi3` hallucine une valeur incorrecte.
- **Q2, Q3** : Fonctionnent parfaitement (citations, précision).
- **Q4, Q5, Q6** : Refus corrects (seuil 0.45).

## Conclusion

**Le Sprint 3 est validé à 83%.** Les 3 tâches principales (prompt strict, refus, citations) sont fonctionnelles. La limitation sur Q1 est documentée et pourra être améliorée dans un sprint ultérieur (recherche hybride, re-ranking, chunking sémantique).

**Décision : passer au Sprint 4.**

# tests_sprints/sprint5/fix_csv_encoding.py
import json
import pandas as pd

# Charger les résultats
with open("data/benchmark_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

# Créer le DataFrame
df = pd.DataFrame(results["results"])

# Sauvegarder en UTF-8 AVEC BOM (pour Excel)
df.to_csv("data/rapport_evaluation_sprint5.csv", index=False, encoding="utf-8-sig")
print("[OK] CSV re-ecrit en UTF-8 avec BOM")
print(f"    {len(df)} lignes")

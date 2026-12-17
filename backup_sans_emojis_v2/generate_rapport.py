# tests_sprints/sprint5/generate_rapport.py
# Sprint 5 - T5 : Générer un rapport PDF des résultats (avec DejaVuSans)
import json
import os
from datetime import datetime
from fpdf import FPDF

# Charger les résultats
with open("data/benchmark_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

# Police Unicode
FONT_PATH = "C:/Windows/Fonts/DejaVuSans.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "C:/Windows/Fonts/arial.ttf"

# Créer le PDF
pdf = FPDF()
pdf.add_page()
pdf.add_font("Custom", "", FONT_PATH)
pdf.add_font("Custom", "B", FONT_PATH)

pdf.set_font("Custom", "B", 20)
pdf.cell(0, 10, "Rapport d'Evaluation RAG", ln=True, align="C")
pdf.set_font("Custom", "", 12)
pdf.cell(0, 10, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}", ln=True, align="C")
pdf.ln(10)

# Resume
pdf.set_font("Custom", "B", 14)
pdf.cell(0, 10, "Resume", ln=True)
pdf.set_font("Custom", "", 11)
pdf.cell(0, 7, f"Nombre de questions evaluees : {results['nb_questions']}", ln=True)
pdf.cell(0, 7, f"Fidelite moyenne : {results['avg_faithfulness']:.2%}", ln=True)
pdf.cell(0, 7, f"Pertinence moyenne : {results['avg_relevance']:.2%}", ln=True)
pdf.cell(0, 7, f"Hallucination moyenne : {results['avg_hallucination']:.2%}", ln=True)
pdf.cell(0, 7, f"Precision du contexte : {results['avg_context_precision']:.2%}", ln=True)
pdf.cell(0, 7, f"Temps total : {results['total_time']:.0f}s", ln=True)
pdf.ln(10)

# Details par question
pdf.set_font("Custom", "B", 14)
pdf.cell(0, 10, "Details par question", ln=True)
pdf.set_font("Custom", "", 9)

for i, r in enumerate(results["results"]):
    pdf.ln(4)
    pdf.set_font("Custom", "B", 10)
    q = r["question"][:80] + ("..." if len(r["question"]) > 80 else "")
    pdf.multi_cell(0, 5, f"Q{i+1}: {q}")
    
    pdf.set_font("Custom", "", 9)
    pdf.cell(0, 5, f"  Fidelite: {r['faithfulness']:.2%} | Pertinence: {r['relevance']:.2%} | Hallucination: {r['hallucination']:.2%}", ln=True)
    pdf.multi_cell(0, 5, f"  Reponse: {r['response'][:200]}...")
    pdf.cell(0, 5, f"  Verite: {r['ground_truth']}", ln=True)

# Sauvegarder
pdf.output("data/rapport_evaluation_sprint5.pdf")
print("[OK] Rapport genere : data/rapport_evaluation_sprint5.pdf")

# Sauvegarder aussi en CSV
import pandas as pd
df = pd.DataFrame(results["results"])
df.to_csv("data/rapport_evaluation_sprint5.csv", index=False, encoding="utf-8")
print("[OK] CSV genere : data/rapport_evaluation_sprint5.csv")

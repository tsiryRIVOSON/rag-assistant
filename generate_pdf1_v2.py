# generate_pdf1_v2.py
# Version avec accents
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

pdf = FPDF()
pdf.add_page()
pdf.set_font("Helvetica", "B", 16)
pdf.cell(0, 10, "Politique de Sécurité des Systèmes d'Information", 0, 1, "C")
pdf.ln(10)

pdf.set_font("Helvetica", "", 11)
pdf.multi_cell(0, 6, """La présente politique de sécurité définit les règles applicables à l'ensemble des collaborateurs.

Les exigences sont les suivantes :
- Longueur minimale des mots de passe : 12 caractères.
- Complexité : majuscule, minuscule, chiffre et caractère spécial.
- Durée de vie : 90 jours maximum.

Le non-respect de cette politique peut entraîner des sanctions.""")
pdf.output("data/documents_a_indexer/politique_securite_v2.pdf")
print("[OK] PDF avec accents généré")

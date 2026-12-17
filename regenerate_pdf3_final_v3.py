# regenerate_pdf3_final_v3.py
# Version avec police Unicode (supporte € et accents)
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

# Trouver une police Unicode disponible
FONT_CANDIDATES = [
    "C:/Windows/Fonts/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/calibri.ttf",
]

FONT_PATH = None
for f in FONT_CANDIDATES:
    if os.path.exists(f):
        FONT_PATH = f
        break

if not FONT_PATH:
    print("[ERREUR] Aucune police Unicode trouvee")
    exit(1)

print(f"[OK] Police utilisee : {FONT_PATH}")

class PDF3(FPDF):
    def __init__(self):
        super().__init__()
        # Ajouter la police Unicode
        self.add_font("Custom", "", FONT_PATH)
        self.add_font("Custom", "B", FONT_PATH)
        self.add_font("Custom", "I", FONT_PATH)
    
    def header(self):
        self.set_font("Custom", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "TechNova Solutions - Rapport Financier Annuel 2025", 0, 1, "C")
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Custom", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()} - Confidentiel", 0, 0, "C")
    
    def chapter_title(self, num, title):
        self.add_page()
        self.set_font("Custom", "B", 18)
        self.set_text_color(139, 92, 246)
        self.cell(0, 15, f"{num}. {title}", 0, 1, "L")
        self.ln(5)
        self.set_text_color(0, 0, 0)
    
    def section(self, title):
        self.set_font("Custom", "B", 13)
        self.set_text_color(59, 130, 246)
        self.cell(0, 10, title, 0, 1, "L")
        self.ln(2)
        self.set_text_color(0, 0, 0)
    
    def body(self, text):
        self.set_font("Custom", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(3)
    
    def bullet(self, text):
        self.set_font("Custom", "", 10)
        self.cell(5, 6, "-")
        self.multi_cell(0, 6, text)
        self.ln(1)
    
    def table(self, headers, rows, col_widths):
        self.set_font("Custom", "B", 9)
        self.set_fill_color(59, 130, 246)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 8, h, 1, 0, "C", fill=True)
        self.ln()
        self.set_font("Custom", "", 9)
        self.set_text_color(0, 0, 0)
        for row in rows:
            for i, val in enumerate(row):
                self.cell(col_widths[i], 7, str(val), 1, 0, "C")
            self.ln()
        self.ln(3)

pdf3 = PDF3()
pdf3.set_auto_page_break(auto=True, margin=20)

# --- Page de garde ---
pdf3.add_page()
pdf3.set_font("Custom", "B", 28)
pdf3.set_text_color(139, 92, 246)
pdf3.ln(60)
pdf3.cell(0, 15, "RAPPORT FINANCIER", 0, 1, "C")
pdf3.cell(0, 15, "ANNUEL 2025", 0, 1, "C")
pdf3.ln(10)
pdf3.set_font("Custom", "", 16)
pdf3.set_text_color(100, 100, 100)
pdf3.cell(0, 10, "TechNova Solutions SA", 0, 1, "C")
pdf3.ln(30)
pdf3.set_font("Custom", "", 12)
pdf3.cell(0, 8, "Exercice clos le 31 décembre 2025", 0, 1, "C")
pdf3.cell(0, 8, "Document confidentiel - Ne pas diffuser", 0, 1, "C")
pdf3.cell(0, 8, "Rédigé par : Direction Financière", 0, 1, "C")
pdf3.cell(0, 8, "Approuvé par : Conseil d'Administration", 0, 1, "C")

# --- Chapitre 1 ---
pdf3.chapter_title("1", "Synthèse de l'année 2025")

pdf3.section("1.1 Faits marquants")
pdf3.body("""L'année 2025 a été marquée par une croissance soutenue de l'activité de TechNova Solutions, portée par le développement de nouvelles offres dans le secteur bancaire et l'expansion sur le marché marocain. Le chiffre d'affaires consolidé atteint 48,3 millions d'euros, en hausse de 18,7% par rapport à 2024.""")

pdf3.body("""Les principaux faits marquants de l'exercice sont :""")
pdf3.bullet("Signature de 3 nouveaux contrats majeurs avec des banques de premier rang (BPCE, Crédit Agricole, Attijariwafa Bank).")
pdf3.bullet("Ouverture d'un nouveau bureau à Casablanca (25 collaborateurs).")
pdf3.bullet("Lancement de la plateforme RAG Assistant, dédiée à l'analyse documentaire intelligente.")
pdf3.bullet("Certification ISO 27001 obtenue en juin 2025.")
pdf3.bullet("Levée de fonds de 8 millions d'euros auprès de Serena Capital.")

pdf3.section("1.2 Indicateurs clés")
pdf3.body("""Les indicateurs financiers clés de l'exercice 2025 sont les suivants :""")

pdf3.table(
    ["Indicateur", "2024", "2025", "Variation"],
    [
        ["Chiffre d'affaires", "40,7 M€", "48,3 M€", "+18,7%"],
        ["Marge brute", "62%", "64%", "+2 pts"],
        ["EBITDA", "6,2 M€", "8,1 M€", "+30,6%"],
        ["Résultat net", "3,1 M€", "4,5 M€", "+45,2%"],
        ["Effectif", "380", "450", "+18,4%"],
        ["Trésorerie", "9,4 M€", "14,2 M€", "+51,1%"],
    ],
    [50, 35, 35, 35]
)

pdf3.body("""Le chiffre d'affaires progresse de 18,7% pour atteindre 48,3 millions d'euros. Le résultat net s'élève à 4,5 millions d'euros, en hausse de 45,2%. La trésorerie atteint 14,2 millions d'euros, renforcée par la levée de fonds.""")

# --- Chapitre 2 ---
pdf3.chapter_title("2", "Analyse du chiffre d'affaires")

pdf3.section("2.1 Répartition par activité")
pdf3.body("""Le chiffre d'affaires se répartit entre trois activités principales :""")

pdf3.table(
    ["Activité", "CA 2024", "CA 2025", "Part 2025", "Croissance"],
    [
        ["Solutions bancaires", "24,8 M€", "30,1 M€", "62,3%", "+21,4%"],
        ["Conseil et intégration", "11,2 M€", "12,4 M€", "25,7%", "+10,7%"],
        ["RAG Assistant (SaaS)", "2,1 M€", "3,5 M€", "7,2%", "+66,7%"],
        ["Maintenance", "2,6 M€", "2,3 M€", "4,8%", "-11,5%"],
        ["Total", "40,7 M€", "48,3 M€", "100%", "+18,7%"],
    ],
    [45, 30, 30, 25, 25]
)

pdf3.body("""Les solutions bancaires représentent 62,3% du chiffre d'affaires et progressent de 21,4%. Le segment RAG Assistant connaît la plus forte croissance (+66,7%), portée par l'intérêt des entreprises pour les solutions d'IA documentaire.""")

pdf3.section("2.2 Répartition géographique")
pdf3.table(
    ["Zone géographique", "CA 2025", "Part"],
    [
        ["France", "31,4 M€", "65,0%"],
        ["Maroc", "8,7 M€", "18,0%"],
        ["Belgique", "4,3 M€", "8,9%"],
        ["Suisse", "2,1 M€", "4,3%"],
        ["Autres", "1,8 M€", "3,8%"],
        ["Total", "48,3 M€", "100%"],
    ],
    [60, 40, 40]
)

pdf3.body("""La France reste le marché principal (65% du CA), mais le Maroc progresse fortement (+34%) grâce à l'ouverture du bureau de Casablanca.""")

# --- Chapitre 3 ---
pdf3.chapter_title("3", "Charges d'exploitation")

pdf3.section("3.1 Répartition des charges")
pdf3.body("""Les charges d'exploitation s'élèvent à 40,2 millions d'euros, en hausse de 12,3% par rapport à 2024. Leur répartition est la suivante :""")

pdf3.table(
    ["Poste de charge", "2024", "2025", "Variation"],
    [
        ["Salaires et charges", "24,1 M€", "27,8 M€", "+15,4%"],
        ["Sous-traitance", "4,2 M€", "4,5 M€", "+7,1%"],
        ["Loyers et charges", "2,8 M€", "3,1 M€", "+10,7%"],
        ["Informatique", "2,1 M€", "2,4 M€", "+14,3%"],
        ["Marketing", "1,9 M€", "2,2 M€", "+15,8%"],
        ["Autres", "0,7 M€", "0,2 M€", "-71,4%"],
        ["Total", "35,8 M€", "40,2 M€", "+12,3%"],
    ],
    [55, 30, 30, 25]
)

pdf3.body("""Les charges de personnel représentent 69% du total. La hausse de 15,4% s'explique par les 70 recrutements réalisés en 2025 (25 à Casablanca, 45 à Paris et Lyon).""")

pdf3.section("3.2 Masse salariale")
pdf3.body("""La masse salariale s'élève à 27,8 millions d'euros, répartie entre :""")
pdf3.bullet("Paris (siège) : 18,4 M€ (220 collaborateurs).")
pdf3.bullet("Lyon : 6,2 M€ (105 collaborateurs).")
pdf3.bullet("Casablanca : 3,2 M€ (25 collaborateurs).")
pdf3.body("""Le salaire moyen brut annuel est de 61 800 euros, en hausse de 3,2% (inflation).""")

# --- Chapitre 4 ---
pdf3.chapter_title("4", "Bilan et situation financière")

pdf3.section("4.1 Bilan simplifié au 31 décembre 2025")
pdf3.body("""Le bilan consolidé de TechNova Solutions présente la structure suivante :""")

pdf3.table(
    ["Actif", "Montant", "Passif", "Montant"],
    [
        ["Immobilisations", "12,4 M€", "Capital social", "5,0 M€"],
        ["Stocks", "0,8 M€", "Réserves", "8,7 M€"],
        ["Créances clients", "11,2 M€", "Résultat", "4,5 M€"],
        ["Trésorerie", "14,2 M€", "Dettes long terme", "8,2 M€"],
        ["", "", "Dettes court terme", "12,2 M€"],
        ["Total actif", "38,6 M€", "Total passif", "38,6 M€"],
    ],
    [40, 30, 40, 30]
)

pdf3.section("4.2 Ratios financiers")
pdf3.table(
    ["Ratio", "2024", "2025", "Norme"],
    [
        ["Endettement / fonds propres", "0,8x", "0,6x", "< 1,5x"],
        ["Marge nette", "7,6%", "9,3%", "> 5%"],
        ["ROE (Return on Equity)", "22,4%", "24,9%", "> 15%"],
        ["Délai de paiement clients", "62 jours", "58 jours", "< 60 jours"],
        ["Délai de paiement fournisseurs", "45 jours", "42 jours", "< 60 jours"],
    ],
    [60, 30, 30, 30]
)

pdf3.body("""Les ratios financiers s'améliorent : le taux d'endettement baisse de 0,8x à 0,6x, la marge nette passe de 7,6% à 9,3%, et le ROE atteint 24,9%. Le délai de paiement clients est maîtrisé à 58 jours.""")

# --- Chapitre 5 ---
pdf3.chapter_title("5", "Investissements et R&D")

pdf3.section("5.1 Investissements 2025")
pdf3.body("""Les investissements de l'année s'élèvent à 3,8 millions d'euros :""")
pdf3.bullet("2,1 M€ en R&D (RAG Assistant, nouveaux modules bancaires).")
pdf3.bullet("0,9 M€ en informatique (serveurs, licences).")
pdf3.bullet("0,5 M€ en aménagement des bureaux (Casablanca).")
pdf3.bullet("0,3 M€ en véhicules et mobilier.")

pdf3.section("5.2 R&D et innovation")
pdf3.body("""Le budget R&D représente 4,3% du chiffre d'affaires, en ligne avec la stratégie d'innovation. Les principaux projets sont :""")
pdf3.bullet("RAG Assistant v2.0 : ajout de la recherche hybride et de l'évaluation Ragas (livraison T2 2026).")
pdf3.bullet("Module anti-blanchiment (AML) basé sur l'IA : développement en cours, pilote chez 2 banques.")
pdf3.bullet("Plateforme de gestion documentaire : refonte prévue pour T3 2026.")
pdf3.body("""TechNova Solutions emploie 35 ingénieurs R&D (8% de l'effectif total).""")

# --- Chapitre 6 ---
pdf3.chapter_title("6", "Perspectives 2026")

pdf3.section("6.1 Objectifs financiers")
pdf3.body("""Pour l'exercice 2026, TechNova Solutions vise :""")
pdf3.bullet("Chiffre d'affaires : 58 M€ (+20%).")
pdf3.bullet("EBITDA : 10 M€ (+23%).")
pdf3.bullet("Résultat net : 5,8 M€ (+29%).")
pdf3.bullet("Effectif : 520 collaborateurs (+15%).")
pdf3.bullet("Trésorerie : 18 M€ (+27%).")

pdf3.section("6.2 Priorités stratégiques")
pdf3.body("""Les priorités stratégiques pour 2026 sont :""")
pdf3.bullet("Accélération commerciale sur le marché marocain (objectif : 15 M€ de CA).")
pdf3.bullet("Lancement de RAG Assistant auprès de 20 nouveaux clients.")
pdf3.bullet("Recrutement de 70 collaborateurs (dont 25 à Casablanca).")
pdf3.bullet("Certification SOC 2 Type II.")
pdf3.bullet("Préparation d'une introduction en bourse (IPO) pour 2028.")

pdf3.section("6.3 Risques identifiés")
pdf3.body("""Les principaux risques pour 2026 sont :""")
pdf3.bullet("Dépendance aux banques françaises (65% du CA) : diversification en cours.")
pdf3.bullet("Concurrence accrue sur le marché du RAG (OpenAI, Mistral, Anthropic).")
pdf3.bullet("Risque de change EUR/MAD (bureau de Casablanca).")
pdf3.bullet("Risque de cybersécurité : renforcement prévu du SOC.")
pdf3.bullet("Pénurie de talents : plan de formation et télétravail pour attirer.")

# --- Chapitre 7 ---
pdf3.chapter_title("7", "Gouvernance et RSE")

pdf3.section("7.1 Conseil d'administration")
pdf3.body("""Le conseil d'administration est composé de 7 membres :""")
pdf3.bullet("Jean Dupont (Président, fondateur).")
pdf3.bullet("Marie Martin (Directrice Générale).")
pdf3.bullet("Pierre Durand (Directeur Financier).")
pdf3.bullet("Sophie Bernard (Administratrice indépendante).")
pdf3.bullet("Laurent Petit (Représentant Serena Capital).")
pdf3.bullet("Isabelle Moreau (Représentante des salariés).")
pdf3.bullet("Ahmed Benali (Administrateur indépendant).")

pdf3.section("7.2 RSE (Responsabilité Sociétale des Entreprises)")
pdf3.body("""TechNova Solutions s'engage sur les axes suivants :""")
pdf3.bullet("Réduction de l'empreinte carbone de 30% d'ici 2030 (objectif SBTi).")
pdf3.bullet("Parité homme/femme dans les instances dirigeantes (objectif 2027).")
pdf3.bullet("Mécénat de compétences auprès d'associations (500 heures/an).")
pdf3.bullet("Politique de télétravail (2 jours/semaine).")

pdf3.section("7.3 Conformité")
pdf3.body("""TechNova Solutions respecte les obligations réglementaires suivantes :""")
pdf3.bullet("RGPD (Règlement Général sur la Protection des Données).")
pdf3.bullet("DORA (Digital Operational Resilience Act) pour les banques.")
pdf3.bullet("ISO 27001 (certifié depuis juin 2025).")
pdf3.bullet("Loi Sapin II (anticorruption).")

# --- Chapitre 8 ---
pdf3.chapter_title("8", "Annexes")

pdf3.section("8.1 Compte de résultat simplifié")
pdf3.table(
    ["Poste", "2024", "2025"],
    [
        ["Chiffre d'affaires", "40,7 M€", "48,3 M€"],
        ["Charges d'exploitation", "-35,8 M€", "-40,2 M€"],
        ["EBITDA", "6,2 M€", "8,1 M€"],
        ["Amortissements", "-1,4 M€", "-1,8 M€"],
        ["Résultat d'exploitation", "4,8 M€", "6,3 M€"],
        ["Résultat financier", "-0,2 M€", "-0,3 M€"],
        ["Impôt sur les sociétés", "-1,5 M€", "-1,5 M€"],
        ["Résultat net", "3,1 M€", "4,5 M€"],
    ],
    [70, 35, 35]
)

pdf3.section("8.2 Glossaire")
pdf3.body("""EBITDA : Earnings Before Interest, Taxes, Depreciation and Amortization (excédent brut d'exploitation).""")
pdf3.body("""ROE : Return on Equity (rentabilité des fonds propres).""")
pdf3.body("""DORA : Digital Operational Resilience Act (règlement européen sur la résilience numérique).""")
pdf3.body("""SBTi : Science Based Targets initiative (initiative pour des objectifs climatiques validés scientifiquement).""")

pdf3.section("8.3 Contact")
pdf3.body("""Pour toute question relative à ce rapport :""")
pdf3.bullet("Direction Financière : finance@technova.fr")
pdf3.bullet("Relations Investisseurs : ir@technova.fr")
pdf3.bullet("Site web : https://technova.fr")

pdf3.output("data/documents_a_indexer/rapport_financier_technova_2025.pdf")
print("[OK] PDF 3 regenere avec accents + tableaux + symbole euro : rapport_financier_technova_2025.pdf")
print(f"     Nombre de pages : {pdf3.page_no()}")

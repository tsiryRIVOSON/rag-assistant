# generate_pdf3.py
# Genere le PDF 3 : Rapport financier annuel 2025
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

class PDF3(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "TechNova Solutions - Rapport Financier Annuel 2025", 0, 1, "C")
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()} - Confidentiel", 0, 0, "C")
    
    def chapter_title(self, num, title):
        self.add_page()
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(139, 92, 246)
        self.cell(0, 15, f"{num}. {title}", 0, 1, "L")
        self.ln(5)
        self.set_text_color(0, 0, 0)
    
    def section(self, title):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(59, 130, 246)
        self.cell(0, 10, title, 0, 1, "L")
        self.ln(2)
        self.set_text_color(0, 0, 0)
    
    def body(self, text):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(3)
    
    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.cell(5, 6, "-")
        self.multi_cell(0, 6, text)
        self.ln(1)
    
    def table(self, headers, rows, col_widths):
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(59, 130, 246)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 8, h, 1, 0, "C", fill=True)
        self.ln()
        self.set_font("Helvetica", "", 9)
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
pdf3.set_font("Helvetica", "B", 28)
pdf3.set_text_color(139, 92, 246)
pdf3.ln(60)
pdf3.cell(0, 15, "RAPPORT FINANCIER", 0, 1, "C")
pdf3.cell(0, 15, "ANNUEL 2025", 0, 1, "C")
pdf3.ln(10)
pdf3.set_font("Helvetica", "", 16)
pdf3.set_text_color(100, 100, 100)
pdf3.cell(0, 10, "TechNova Solutions SA", 0, 1, "C")
pdf3.ln(30)
pdf3.set_font("Helvetica", "", 12)
pdf3.cell(0, 8, "Exercice clos le 31 decembre 2025", 0, 1, "C")
pdf3.cell(0, 8, "Document confidentiel - Ne pas diffuser", 0, 1, "C")
pdf3.cell(0, 8, "Redige par : Direction Financiere", 0, 1, "C")
pdf3.cell(0, 8, "Approuve par : Conseil d'Administration", 0, 1, "C")

# --- Chapitre 1 ---
pdf3.chapter_title("1", "Synthese de l'annee 2025")

pdf3.section("1.1 Faits marquants")
pdf3.body("""L'annee 2025 a ete marquee par une croissance soutenue de l'activite de TechNova Solutions, portee par le developpement de nouvelles offres dans le secteur bancaire et l'expansion sur le marche marocain. Le chiffre d'affaires consolidé atteint 48,3 millions d'euros, en hausse de 18,7% par rapport a 2024.""")

pdf3.body("""Les principaux faits marquants de l'exercice sont :""")
pdf3.bullet("Signature de 3 nouveaux contrats majeurs avec des banques de premier rang (BPCE, Credit Agricole, Attijariwafa Bank).")
pdf3.bullet("Ouverture d'un nouveau bureau a Casablanca (25 collaborateurs).")
pdf3.bullet("Lancement de la plateforme RAG Assistant, dediee a l'analyse documentaire intelligente.")
pdf3.bullet("Certification ISO 27001 obtenue en juin 2025.")
pdf3.bullet("Levee de fonds de 8 millions d'euros aupres de Serena Capital.")

pdf3.section("1.2 Indicateurs cles")
pdf3.body("""Les indicateurs financiers cles de l'exercice 2025 sont les suivants :""")

pdf3.table(
    ["Indicateur", "2024", "2025", "Variation"],
    [
        ["Chiffre d'affaires", "40,7 M EUR", "48,3 M EUR", "+18,7%"],
        ["Marge brute", "62%", "64%", "+2 pts"],
        ["EBITDA", "6,2 M EUR", "8,1 M EUR", "+30,6%"],
        ["Resultat net", "3,1 M EUR", "4,5 M EUR", "+45,2%"],
        ["Effectif", "380", "450", "+18,4%"],
        ["Tresorerie", "9,4 M EUR", "14,2 M EUR", "+51,1%"],
    ],
    [50, 35, 35, 35]
)

pdf3.body("""Le chiffre d'affaires progresse de 18,7% pour atteindre 48,3 millions d'euros. Le resultat net s'eleve a 4,5 millions d'euros, en hausse de 45,2%. La tresorerie atteint 14,2 millions d'euros, renforcee par la levee de fonds.""")

# --- Chapitre 2 ---
pdf3.chapter_title("2", "Analyse du chiffre d'affaires")

pdf3.section("2.1 Repartition par activite")
pdf3.body("""Le chiffre d'affaires se repartit entre trois activites principales :""")

pdf3.table(
    ["Activite", "CA 2024", "CA 2025", "Part 2025", "Croissance"],
    [
        ["Solutions bancaires", "24,8 M EUR", "30,1 M EUR", "62,3%", "+21,4%"],
        ["Conseil et integration", "11,2 M EUR", "12,4 M EUR", "25,7%", "+10,7%"],
        ["RAG Assistant (SaaS)", "2,1 M EUR", "3,5 M EUR", "7,2%", "+66,7%"],
        ["Maintenance", "2,6 M EUR", "2,3 M EUR", "4,8%", "-11,5%"],
        ["Total", "40,7 M EUR", "48,3 M EUR", "100%", "+18,7%"],
    ],
    [45, 30, 30, 25, 25]
)

pdf3.body("""Les solutions bancaires representent 62,3% du chiffre d'affaires et progressent de 21,4%. Le segment RAG Assistant connait la plus forte croissance (+66,7%), portee par l'interet des entreprises pour les solutions d'IA documentaire.""")

pdf3.section("2.2 Repartition geographique")
pdf3.table(
    ["Zone geographique", "CA 2025", "Part"],
    [
        ["France", "31,4 M EUR", "65,0%"],
        ["Maroc", "8,7 M EUR", "18,0%"],
        ["Belgique", "4,3 M EUR", "8,9%"],
        ["Suisse", "2,1 M EUR", "4,3%"],
        ["Autres", "1,8 M EUR", "3,8%"],
        ["Total", "48,3 M EUR", "100%"],
    ],
    [60, 40, 40]
)

pdf3.body("""La France reste le marche principal (65% du CA), mais le Maroc progresse fortement (+34%) grace a l'ouverture du bureau de Casablanca.""")

# --- Chapitre 3 ---
pdf3.chapter_title("3", "Charges d'exploitation")

pdf3.section("3.1 Repartition des charges")
pdf3.body("""Les charges d'exploitation s'elevent a 40,2 millions d'euros, en hausse de 12,3% par rapport a 2024. Leur repartition est la suivante :""")

pdf3.table(
    ["Poste de charge", "2024", "2025", "Variation"],
    [
        ["Salaires et charges", "24,1 M EUR", "27,8 M EUR", "+15,4%"],
        ["Sous-traitance", "4,2 M EUR", "4,5 M EUR", "+7,1%"],
        ["Loyers et charges", "2,8 M EUR", "3,1 M EUR", "+10,7%"],
        ["Informatique", "2,1 M EUR", "2,4 M EUR", "+14,3%"],
        ["Marketing", "1,9 M EUR", "2,2 M EUR", "+15,8%"],
        ["Autres", "0,7 M EUR", "0,2 M EUR", "-71,4%"],
        ["Total", "35,8 M EUR", "40,2 M EUR", "+12,3%"],
    ],
    [55, 30, 30, 25]
)

pdf3.body("""Les charges de personnel representent 69% du total. La hausse de 15,4% s'explique par les 70 recrutements realises en 2025 (25 a Casablanca, 45 a Paris et Lyon).""")

pdf3.section("3.2 Masse salariale")
pdf3.body("""La masse salariale s'eleve a 27,8 millions d'euros, repartie entre :""")
pdf3.bullet("Paris (siege) : 18,4 M EUR (220 collaborateurs).")
pdf3.bullet("Lyon : 6,2 M EUR (105 collaborateurs).")
pdf3.bullet("Casablanca : 3,2 M EUR (25 collaborateurs).")
pdf3.body("""Le salaire moyen brut annuel est de 61 800 euros, en hausse de 3,2% (inflation).""")

# --- Chapitre 4 ---
pdf3.chapter_title("4", "Bilan et situation financiere")

pdf3.section("4.1 Bilan simplifie au 31 decembre 2025")
pdf3.body("""Le bilan consolide de TechNova Solutions presente la structure suivante :""")

pdf3.table(
    ["Actif", "Montant", "Passif", "Montant"],
    [
        ["Immobilisations", "12,4 M EUR", "Capital social", "5,0 M EUR"],
        ["Stocks", "0,8 M EUR", "Reserves", "8,7 M EUR"],
        ["Creances clients", "11,2 M EUR", "Resultat", "4,5 M EUR"],
        ["Tresorerie", "14,2 M EUR", "Dettes long terme", "8,2 M EUR"],
        ["", "", "Dettes court terme", "12,2 M EUR"],
        ["Total actif", "38,6 M EUR", "Total passif", "38,6 M EUR"],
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
        ["Delai de paiement clients", "62 jours", "58 jours", "< 60 jours"],
        ["Delai de paiement fournisseurs", "45 jours", "42 jours", "< 60 jours"],
    ],
    [60, 30, 30, 30]
)

pdf3.body("""Les ratios financiers s'ameliorent : le taux d'endettement baisse de 0,8x a 0,6x, la marge nette passe de 7,6% a 9,3%, et le ROE atteint 24,9%. Le delai de paiement clients est maitrise a 58 jours.""")

# --- Chapitre 5 ---
pdf3.chapter_title("5", "Investissements et R&D")

pdf3.section("5.1 Investissements 2025")
pdf3.body("""Les investissements de l'annee s'elevent a 3,8 millions d'euros :""")
pdf3.bullet("2,1 M EUR en R&D (RAG Assistant, nouveaux modules bancaires).")
pdf3.bullet("0,9 M EUR en informatique (serveurs, licences).")
pdf3.bullet("0,5 M EUR en amenagement des bureaux (Casablanca).")
pdf3.bullet("0,3 M EUR en vehicules et mobilier.")

pdf3.section("5.2 R&D et innovation")
pdf3.body("""Le budget R&D represente 4,3% du chiffre d'affaires, en ligne avec la strategie d'innovation. Les principaux projets sont :""")
pdf3.bullet("RAG Assistant v2.0 : ajout de la recherche hybride et de l'evaluation Ragas (livraison T2 2026).")
pdf3.bullet("Module anti-blanchiment (AML) base sur l'IA : developpement en cours, pilote chez 2 banques.")
pdf3.bullet("Plateforme de gestion documentaire : refonte prevue pour T3 2026.")
pdf3.body("""TechNova Solutions emploie 35 ingenieurs R&D (8% de l'effectif total).""")

# --- Chapitre 6 ---
pdf3.chapter_title("6", "Perspectives 2026")

pdf3.section("6.1 Objectifs financiers")
pdf3.body("""Pour l'exercice 2026, TechNova Solutions vise :""")
pdf3.bullet("Chiffre d'affaires : 58 M EUR (+20%).")
pdf3.bullet("EBITDA : 10 M EUR (+23%).")
pdf3.bullet("Resultat net : 5,8 M EUR (+29%).")
pdf3.bullet("Effectif : 520 collaborateurs (+15%).")
pdf3.bullet("Tresorerie : 18 M EUR (+27%).")

pdf3.section("6.2 Priorites strategiques")
pdf3.body("""Les priorités strategiques pour 2026 sont :""")
pdf3.bullet("Acceleration commerciale sur le marche marocain (objectif : 15 M EUR de CA).")
pdf3.bullet("Lancement de RAG Assistant aupres de 20 nouveaux clients.")
pdf3.bullet("Recrutement de 70 collaborateurs (dont 25 a Casablanca).")
pdf3.bullet("Certification SOC 2 Type II.")
pdf3.bullet("Preparation d'une introduction en bourse (IPO) pour 2028.")

pdf3.section("6.3 Risques identifies")
pdf3.body("""Les principaux risques pour 2026 sont :""")
pdf3.bullet("Dependance aux banques francaises (65% du CA) : diversification en cours.")
pdf3.bullet("Concurrence accrue sur le marche du RAG (OpenAI, Mistral, Anthropic).")
pdf3.bullet("Risque de change EUR/MAD (bureau de Casablanca).")
pdf3.bullet("Risque de cybersecurite : renforcement prevu du SOC.")
pdf3.bullet("Penurie de talents : plan de formation et teletravail pour attirer.")

# --- Chapitre 7 ---
pdf3.chapter_title("7", "Gouvernance et RSE")

pdf3.section("7.1 Conseil d'administration")
pdf3.body("""Le conseil d'administration est compose de 7 membres :""")
pdf3.bullet("Jean Dupont (President, fondateur).")
pdf3.bullet("Marie Martin (Directrice Generale).")
pdf3.bullet("Pierre Durand (Directeur Financier).")
pdf3.bullet("Sophie Bernard (Administratrice independante).")
pdf3.bullet("Laurent Petit (Representant Serena Capital).")
pdf3.bullet("Isabelle Moreau (Representante des salaries).")
pdf3.bullet("Ahmed Benali (Administrateur independant).")

pdf3.section("7.2 RSE (Responsabilite Societale des Entreprises)")
pdf3.body("""TechNova Solutions s'engage sur les axes suivants :""")
pdf3.bullet("Reduction de l'empreinte carbone de 30% d'ici 2030 (objectif SBTi).")
pdf3.bullet("Parite homme/femme dans les instances dirigeantes (objectif 2027).")
pdf3.bullet("Mecenat de competences aupres d'associations (500 heures/an).")
pdf3.bullet("Politique de teletravail (2 jours/semaine).")

pdf3.section("7.3 Conformite")
pdf3.body("""TechNova Solutions respecte les obligations reglementaires suivantes :""")
pdf3.bullet("RGPD (Reglement General sur la Protection des Donnees).")
pdf3.bullet("DORA (Digital Operational Resilience Act) pour les banques.")
pdf3.bullet("ISO 27001 (certifie depuis juin 2025).")
pdf3.bullet("Loi Sapin II (anticorruption).")

# --- Chapitre 8 ---
pdf3.chapter_title("8", "Annexes")

pdf3.section("8.1 Compte de resultat simplifie")
pdf3.table(
    ["Poste", "2024", "2025"],
    [
        ["Chiffre d'affaires", "40,7 M EUR", "48,3 M EUR"],
        ["Charges d'exploitation", "-35,8 M EUR", "-40,2 M EUR"],
        ["EBITDA", "6,2 M EUR", "8,1 M EUR"],
        ["Amortissements", "-1,4 M EUR", "-1,8 M EUR"],
        ["Resultat d'exploitation", "4,8 M EUR", "6,3 M EUR"],
        ["Resultat financier", "-0,2 M EUR", "-0,3 M EUR"],
        ["Impot sur les societes", "-1,5 M EUR", "-1,5 M EUR"],
        ["Resultat net", "3,1 M EUR", "4,5 M EUR"],
    ],
    [70, 35, 35]
)

pdf3.section("8.2 Glossaire")
pdf3.body("""EBITDA : Earnings Before Interest, Taxes, Depreciation and Amortization (excedent brut d'exploitation).""")
pdf3.body("""ROE : Return on Equity (rentabilite des fonds propres).""")
pdf3.body("""DORA : Digital Operational Resilience Act (reglement europeen sur la resilience numerique).""")
pdf3.body("""SBTi : Science Based Targets initiative (initiative pour des objectifs climatiques valides scientifiquement).""")

pdf3.section("8.3 Contact")
pdf3.body("""Pour toute question relative a ce rapport :""")
pdf3.bullet("Direction Financiere : finance@technova.fr")
pdf3.bullet("Relations Investisseurs : ir@technova.fr")
pdf3.bullet("Site web : https://technova.fr")

pdf3.output("data/documents_a_indexer/rapport_financier_technova_2025.pdf")
print("[OK] PDF 3 cree : rapport_financier_technova_2025.pdf")
print(f"     Nombre de pages : {pdf3.page_no()}")

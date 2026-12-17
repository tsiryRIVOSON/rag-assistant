# generate_all_pdfs_v2.py
# Genere les 3 PDFs avec accents (police DejaVuSans)
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

# Trouver une police TrueType sur Windows
FONT_PATHS = [
    "C:/Windows/Fonts/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
]
FONT_PATH = next((f for f in FONT_PATHS if os.path.exists(f)), None)

if not FONT_PATH:
    print("[ERREUR] Aucune police TrueType trouvee")
    exit(1)

print(f"[OK] Police utilisee : {FONT_PATH}")

def create_pdf(filename, title, chapters):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    
    # Ajouter la police
    pdf.add_font("Custom", "", FONT_PATH)
    pdf.add_font("Custom", "B", FONT_PATH)
    
    # Page de garde
    pdf.add_page()
    pdf.set_font("Custom", "B", 24)
    pdf.ln(80)
    pdf.multi_cell(0, 15, title, align="C")
    
    # Chapitres
    for chapter_title, chapter_text in chapters:
        pdf.add_page()
        pdf.set_font("Custom", "B", 16)
        pdf.multi_cell(0, 10, chapter_title)
        pdf.ln(5)
        pdf.set_font("Custom", "", 11)
        pdf.multi_cell(0, 6, chapter_text)
        pdf.ln(10)
    
    pdf.output(f"data/documents_a_indexer/{filename}")
    print(f"[OK] {filename} : {pdf.page_no()} pages")

# ===== PDF 1 : Politique de sécurité =====
create_pdf(
    "politique_securite_technova.pdf",
    "Politique de Sécurité des Systèmes d'Information",
    [
        ("1. Introduction",
         """La présente politique de sécurité définit les règles et principes applicables à l'ensemble des collaborateurs, prestataires et partenaires de TechNova Solutions.
         
Elle s'inscrit dans le cadre de la norme ISO 27001 et du règlement général sur la protection des données (RGPD).

TechNova Solutions est une entreprise spécialisée dans le développement de solutions logicielles pour le secteur bancaire, avec plus de 450 collaborateurs répartis sur 3 sites (Paris, Lyon, Casablanca)."""),
        
        ("2. Gestion des mots de passe",
         """Les mots de passe constituent la première ligne de défense contre les accès non autorisés.

Exigences :
- Longueur minimale : 12 caractères.
- Complexité : au moins une majuscule, une minuscule, un chiffre et un caractère spécial.
- Durée de vie : 90 jours maximum.
- Historique : les 5 derniers mots de passe ne peuvent pas être réutilisés.
- Verrouillage après 3 tentatives échouées."""),
        
        ("3. Contrôle d'accès",
         """Chaque collaborateur ne doit disposer que des droits strictement nécessaires à l'exercice de ses fonctions.

L'authentification multifacteur (MFA) est obligatoire pour :
- L'accès aux applications métier.
- L'accès aux systèmes d'administration.
- L'accès aux environnements de production.
- L'accès VPN pour le télétravail."""),
        
        ("4. Protection des données",
         """Les données de TechNova Solutions sont classées en 4 catégories :
- Publique : communiqués, site web.
- Interne : documents de travail.
- Confidentielle : données clients, RH.
- Secret : codes source, clés API.

Toutes les données sensibles sont chiffrées (AES-256 au repos, TLS 1.3 en transit)."""),
    ]
)

# ===== PDF 2 : Manuel utilisateur RAG =====
create_pdf(
    "manuel_utilisateur_rag.pdf",
    "RAG Assistant - Manuel Utilisateur",
    [
        ("1. Présentation du RAG",
         """Le RAG (Retrieval-Augmented Generation) est une technique qui combine la recherche d'information et la génération de texte par un modèle de langage.

Principe :
1. L'utilisateur pose une question.
2. Le système recherche les passages pertinents dans les documents indexés.
3. Le modèle génère une réponse basée uniquement sur ces passages.
4. La réponse est citée avec la source exacte.

Cette approche évite les hallucinations et garantit que les réponses sont fondées sur des documents réels."""),
        
        ("2. Installation",
         """Pré-requis :
- Windows 10/11, macOS ou Linux.
- Python 3.12.
- 8 Go de RAM minimum.
- 5 Go d'espace disque libre.

Installation d'Ollama :
> ollama --version
> ollama pull phi3

Installation du projet :
> python -m venv venv
> .\\venv\\Scripts\\Activate.ps1
> pip install -r requirements.txt
> python setup_nltk.py"""),
        
        ("3. Utilisation",
         """Lancement de l'interface :
> streamlit run src/ui/app.py

L'interface s'ouvre à l'adresse http://localhost:8501.

Onglets disponibles :
- Dashboard : métriques et performances.
- Documents : import et gestion des PDFs.
- Chat : poser des questions sur les documents.
- Évaluation : résultats d'évaluation Ragas."""),
        
        ("4. Dépannage",
         """Erreurs courantes :

ModuleNotFoundError : une dépendance est manquante. Exécutez pip install -r requirements.txt.

Connection error dans Streamlit : le serveur a crashé. Vérifiez les logs dans le terminal.

Ollama n'est pas installé : Ollama n'est pas dans le PATH. Réinstallez Ollama.

Modèle non trouvé : exécutez ollama pull phi3."""),
    ]
)

# ===== PDF 3 : Rapport financier =====
create_pdf(
    "rapport_financier_technova_2025.pdf",
    "Rapport Financier Annuel 2025",
    [
        ("1. Synthèse de l'année 2025",
         """L'année 2025 a été marquée par une croissance soutenue de l'activité de TechNova Solutions.

Faits marquants :
- Signature de 3 nouveaux contrats majeurs avec des banques de premier rang.
- Ouverture d'un nouveau bureau à Casablanca (25 collaborateurs).
- Lancement de la plateforme RAG Assistant.
- Certification ISO 27001 obtenue en juin 2025.
- Levée de fonds de 8 millions d'euros auprès de Serena Capital.

Indicateurs clés :
- Chiffre d'affaires : 48,3 M€ (+18,7%).
- EBITDA : 8,1 M€ (+30,6%).
- Résultat net : 4,5 M€ (+45,2%).
- Effectif : 450 collaborateurs (+18,4%)."""),
        
        ("2. Analyse du chiffre d'affaires",
         """Répartition par activité :
- Solutions bancaires : 30,1 M€ (62,3%).
- Conseil et intégration : 12,4 M€ (25,7%).
- RAG Assistant (SaaS) : 3,5 M€ (7,2%).
- Maintenance : 2,3 M€ (4,8%).

Répartition géographique :
- France : 31,4 M€ (65,0%).
- Maroc : 8,7 M€ (18,0%).
- Belgique : 4,3 M€ (8,9%).
- Suisse : 2,1 M€ (4,3%)."""),
        
        ("3. Charges d'exploitation",
         """Les charges d'exploitation s'élèvent à 40,2 millions d'euros.

Répartition :
- Salaires et charges : 27,8 M€ (69%).
- Sous-traitance : 4,5 M€.
- Loyers et charges : 3,1 M€.
- Informatique : 2,4 M€.
- Marketing : 2,2 M€.

La masse salariale s'élève à 27,8 millions d'euros, répartie entre Paris (18,4 M€), Lyon (6,2 M€) et Casablanca (3,2 M€)."""),
        
        ("4. Perspectives 2026",
         """Objectifs financiers :
- Chiffre d'affaires : 58 M€ (+20%).
- EBITDA : 10 M€ (+23%).
- Résultat net : 5,8 M€ (+29%).
- Effectif : 520 collaborateurs (+15%).

Priorités stratégiques :
- Accélération commerciale sur le marché marocain.
- Lancement de RAG Assistant auprès de 20 nouveaux clients.
- Certification SOC 2 Type II.
- Préparation d'une introduction en bourse pour 2028."""),
    ]
)

print("\n[OK] Les 3 PDFs ont ete regeneres avec accents")

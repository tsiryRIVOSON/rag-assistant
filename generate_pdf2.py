# generate_pdf2.py
# Genere le PDF 2 : Manuel utilisateur du RAG Assistant
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

class PDF2(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "RAG Assistant - Manuel Utilisateur", 0, 1, "C")
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")
    
    def chapter_title(self, num, title):
        self.add_page()
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(16, 185, 129)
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
    
    def code(self, text):
        self.set_font("Courier", "", 9)
        self.set_fill_color(240, 240, 240)
        self.multi_cell(0, 5, text, fill=True)
        self.ln(3)
        self.set_font("Helvetica", "", 10)
    
    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.cell(5, 6, "-")
        self.multi_cell(0, 6, text)
        self.ln(1)

pdf2 = PDF2()
pdf2.set_auto_page_break(auto=True, margin=20)

# --- Page de garde ---
pdf2.add_page()
pdf2.set_font("Helvetica", "B", 28)
pdf2.set_text_color(16, 185, 129)
pdf2.ln(60)
pdf2.cell(0, 15, "RAG ASSISTANT", 0, 1, "C")
pdf2.cell(0, 15, "MANUEL UTILISATEUR", 0, 1, "C")
pdf2.ln(10)
pdf2.set_font("Helvetica", "", 16)
pdf2.set_text_color(100, 100, 100)
pdf2.cell(0, 10, "Version 1.0", 0, 1, "C")
pdf2.ln(30)
pdf2.set_font("Helvetica", "", 12)
pdf2.cell(0, 8, "Assistant RAG base sur Ollama et FAISS", 0, 1, "C")
pdf2.cell(0, 8, "Date : 20 novembre 2026", 0, 1, "C")
pdf2.cell(0, 8, "Contact : support@rag-assistant.fr", 0, 1, "C")

# --- Chapitre 1 ---
pdf2.chapter_title("1", "Presentation du RAG Assistant")

pdf2.section("1.1 Qu'est-ce que le RAG ?")
pdf2.body("""Le RAG (Retrieval-Augmented Generation) est une technique qui combine la recherche d'information et la generation de texte par un modele de langage (LLM). Le principe est simple :""")
pdf2.body("""1. L'utilisateur pose une question.
2. Le systeme recherche les passages pertinents dans les documents indexes.
3. Le modele de langage genere une reponse basee uniquement sur ces passages.
4. La reponse est citee avec la source exacte.""")
pdf2.body("""Cette approche evite les hallucinations (inventions) du modele et garantit que les reponses sont fondees sur des documents reels.""")

pdf2.section("1.2 Fonctionnalites")
pdf2.body("""Le RAG Assistant propose les fonctionnalites suivantes :""")
pdf2.bullet("Import de documents PDF (jusqu'a 200 Mo par fichier).")
pdf2.bullet("Indexation automatique des documents dans une base vectorielle FAISS.")
pdf2.bullet("Recherche hybride (BM25 + embeddings).")
pdf2.bullet("Generation de reponses avec le modele phi3 (2.2 Go).")
pdf2.bullet("Citation automatique des sources (document, page, extrait).")
pdf2.bullet("Refus de repondre si l'information n'est pas dans les documents.")
pdf2.bullet("Evaluation des reponses (fidelite, pertinence, hallucination).")
pdf2.bullet("Tableau de bord des performances.")

pdf2.section("1.3 Architecture technique")
pdf2.body("""Le systeme repose sur les composants suivants :""")
pdf2.bullet("Frontend : Streamlit (interface web).")
pdf2.bullet("Backend : Python 3.12.")
pdf2.bullet("LLM : Ollama + phi3 (2.2 Go).")
pdf2.bullet("Embeddings : all-MiniLM-L6-v2 (384 dimensions).")
pdf2.bullet("Base vectorielle : FAISS (IndexFlatIP).")
pdf2.bullet("Extraction PDF : pypdf.")
pdf2.bullet("Chunking : IntelligentChunker (512 caracteres, overlap 51).")

# --- Chapitre 2 ---
pdf2.chapter_title("2", "Installation")

pdf2.section("2.1 Pre-requis")
pdf2.body("""Avant d'installer le RAG Assistant, assurez-vous de disposer de :""")
pdf2.bullet("Windows 10/11, macOS ou Linux.")
pdf2.bullet("Python 3.12 (PAS 3.13 ou 3.14).")
pdf2.bullet("8 Go de RAM minimum (16 Go recommande).")
pdf2.bullet("5 Go d'espace disque libre.")
pdf2.bullet("Ollama installe et configure.")

pdf2.section("2.2 Installation d'Ollama")
pdf2.body("""Telechargez Ollama depuis le site officiel : https://ollama.com""")
pdf2.body("""Sur Windows, executez l'installateur puis ouvrez un terminal :""")
pdf2.code("""> ollama --version
> ollama pull phi3
> ollama pull qwen:0.5b""")
pdf2.body("""Le modele phi3 (2.2 Go) est utilise pour la generation. Le modele qwen:0.5b (394 Mo) peut etre utilise pour les tests rapides.""")

pdf2.section("2.3 Installation du projet")
pdf2.body("""Clonez le projet puis installez les dependances :""")
pdf2.code("""> git clone https://github.com/votre-repo/rag-assistant.git
> cd rag-assistant
> python -m venv venv
> .\\venv\\Scripts\\Activate.ps1
> pip install -r requirements.txt
> python setup_nltk.py""")
pdf2.body("""Le script setup_nltk.py telecharge les donnees NLTK necessaires (punkt_tab, stopwords, wordnet).""")

pdf2.section("2.4 Verification de l'installation")
pdf2.body("""Pour verifier que tout fonctionne :""")
pdf2.code("""> python tests_sprints/sprint1/test_extract.py
> python tests_sprints/sprint1/test_ollama_rag.py""")
pdf2.body("""Si les deux scripts affichent des resultats sans erreur, l'installation est reussie.""")

# --- Chapitre 3 ---
pdf2.chapter_title("3", "Utilisation de l'interface")

pdf2.section("3.1 Lancement")
pdf2.body("""Pour lancer l'interface Streamlit :""")
pdf2.code("""> streamlit run src/ui/app.py""")
pdf2.body("""L'interface s'ouvre dans votre navigateur a l'adresse http://localhost:8501.""")

pdf2.section("3.2 Onglet Dashboard")
pdf2.body("""Le tableau de bord affiche les metriques suivantes :""")
pdf2.bullet("Nombre de documents indexes.")
pdf2.bullet("Nombre de chunks en base.")
pdf2.bullet("Nombre de requetes traitees.")
pdf2.bullet("Taux de fidelite moyen.")
pdf2.bullet("Taux d'hallucination moyen.")
pdf2.body("""Un graphique interactif montre l'evolution des performances dans le temps.""")

pdf2.section("3.3 Onglet Documents")
pdf2.body("""Cet onglet permet de gerer les documents :""")
pdf2.bullet("Importer des PDFs par glisser-deposer.")
pdf2.bullet("Voir la liste des documents indexes.")
pdf2.bullet("Supprimer un document (bouton rouge).")
pdf2.bullet("Voir le nombre de chunks par document.")
pdf2.body("""L'importation d'un document declenche automatiquement : extraction du texte, chunking, generation des embeddings et indexation dans FAISS.""")

pdf2.section("3.4 Onglet Chat")
pdf2.body("""L'interface de chat permet de poser des questions sur les documents indexes. Le systeme :""")
pdf2.body("""1. Genere l'embedding de la question.
2. Recherche les 3 chunks les plus pertinents.
3. Verifie que le score de pertinence est superieur au seuil (0.45).
4. Genere une reponse avec phi3 en citant les sources.
5. Affiche les metriques (fidelite, pertinence, hallucination).""")
pdf2.body("""Si la pertinence est trop basse, le systeme refuse de repondre : "Information non presente dans les documents fournis.""")

pdf2.section("3.5 Onglet Evaluation")
pdf2.body("""Cet onglet presente les resultats d'evaluation Ragas :""")
pdf2.bullet("Tableau des requetes avec fidelite, pertinence et hallucination.")
pdf2.bullet("Graphique radar des performances.")
pdf2.bullet("Metriques cles (precision moyenne, latence, score Ragas).")
pdf2.bullet("Export CSV et PDF des evaluations.")

# --- Chapitre 4 ---
pdf2.chapter_title("4", "Configuration avancee")

pdf2.section("4.1 Parametres d'indexation")
pdf2.body("""Dans la barre laterale, vous pouvez ajuster :""")
pdf2.bullet("Methode de chunking : semantic, fixed, paragraph.")
pdf2.bullet("Taille max des chunks (128 a 2048 caracteres).")
pdf2.bullet("Chevauchement (0 a 256 caracteres).")
pdf2.bullet("Nombre max de chunks (10 a 2000).")

pdf2.section("4.2 Choix du modele")
pdf2.body("""Trois modeles sont disponibles :""")
pdf2.bullet("qwen:0.5b (394 Mo) : rapide, pour les tests.")
pdf2.bullet("phi3 (2.2 Go) : equilibre, recommande.")
pdf2.bullet("qwen:latest (2.3 Go) : bon en francais.")
pdf2.body("""Le modele peut etre change a chaud dans la barre laterale sans redemarrer l'application.""")

pdf2.section("4.3 Seuil de pertinence")
pdf2.body("""Le seuil de pertinence determine si le systeme accepte de repondre. Par defaut : 0.45.""")
pdf2.bullet("Seuil bas (0.3) : plus de reponses mais risque d'hallucinations.")
pdf2.bullet("Seuil haut (0.6) : reponses plus fiables mais plus de refus.")
pdf2.body("""Le seuil optimal depend de votre cas d'usage. Pour des documents techniques, 0.45 est recommande.""")

# --- Chapitre 5 ---
pdf2.chapter_title("5", "Depannage")

pdf2.section("5.1 Erreurs courantes")
pdf2.body("""Erreur "ModuleNotFoundError" : une dependance est manquante. Executez pip install -r requirements.txt.""")

pdf2.body("""Erreur "Connection error" dans Streamlit : le serveur a crashé. Verifiez les logs dans le terminal.""")

pdf2.body("""Erreur "Ollama n'est pas installe" : Ollama n'est pas dans le PATH. Reinstallez Ollama.""")

pdf2.body("""Erreur "Modele non trouve" : le modele n'est pas telecharge. Executez ollama pull phi3.""")

pdf2.section("5.2 Performances")
pdf2.body("""Si les reponses sont trop lentes :""")
pdf2.bullet("Reduisez la taille des chunks (256 au lieu de 512).")
pdf2.bullet("Utilisez qwen:0.5b pour les tests.")
pdf2.bullet("Limitez le nombre de documents indexes.")

pdf2.body("""Si les reponses sont de mauvaise qualite :""")
pdf2.bullet("Augmentez le seuil de pertinence (0.5).")
pdf2.bullet("Utilisez un modele plus grand (qwen:latest).")
pdf2.bullet("Verifiez la qualite des PDFs (texte extractible).")

pdf2.section("5.3 Logs et debug")
pdf2.body("""Les logs sont disponibles dans le terminal. Pour plus de details :""")
pdf2.code("""> streamlit run src/ui/app.py --logger.level=debug""")

# --- Chapitre 6 ---
pdf2.chapter_title("6", "Support et contact")

pdf2.section("6.1 Documentation")
pdf2.body("""La documentation complete est disponible dans le dossier docs/ du projet. Elle contient :""")
pdf2.bullet("Guide d'installation detaille.")
pdf2.bullet("Architecture technique.")
pdf2.bullet("API reference.")
pdf2.bullet("FAQ.")

pdf2.section("6.2 Contact")
pdf2.body("""Pour toute question ou probleme :""")
pdf2.bullet("Email : support@rag-assistant.fr")
pdf2.bullet("GitHub Issues : https://github.com/votre-repo/rag-assistant/issues")
pdf2.bullet("Documentation : https://rag-assistant.readthedocs.io")

pdf2.section("6.3 Licence")
pdf2.body("""Le RAG Assistant est distribue sous licence MIT. Vous etes libre de l'utiliser, de le modifier et de le redistribuer, y compris pour des usages commerciaux.""")

pdf2.output("data/documents_a_indexer/manuel_utilisateur_rag.pdf")
print("[OK] PDF 2 cree : manuel_utilisateur_rag.pdf")
print(f"     Nombre de pages : {pdf2.page_no()}")

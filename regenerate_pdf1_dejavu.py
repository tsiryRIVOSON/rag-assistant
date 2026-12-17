# regenerate_pdf1_dejavu.py
# Regenere le PDF 1 (Politique de securite) avec accents + DejaVuSans
import os
from fpdf import FPDF

os.makedirs("data/documents_a_indexer", exist_ok=True)

# Police Unicode
FONT_PATH = "C:/Windows/Fonts/DejaVuSans.ttf"
if not os.path.exists(FONT_PATH):
    FONT_PATH = "C:/Windows/Fonts/arial.ttf"

class PDF1(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("Custom", "", FONT_PATH)
        self.add_font("Custom", "B", FONT_PATH)
        self.add_font("Custom", "I", FONT_PATH)
    
    def header(self):
        self.set_font("Custom", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "TechNova Solutions - Politique de Sécurité IT", 0, 1, "C")
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Custom", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")
    
    def chapter_title(self, num, title):
        self.add_page()
        self.set_font("Custom", "B", 18)
        self.set_text_color(30, 58, 138)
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

pdf1 = PDF1()
pdf1.set_auto_page_break(auto=True, margin=20)

# --- Page de garde ---
pdf1.add_page()
pdf1.set_font("Custom", "B", 28)
pdf1.set_text_color(30, 58, 138)
pdf1.ln(60)
pdf1.cell(0, 15, "POLITIQUE DE SÉCURITÉ", 0, 1, "C")
pdf1.cell(0, 15, "DES SYSTÈMES D'INFORMATION", 0, 1, "C")
pdf1.ln(10)
pdf1.set_font("Custom", "", 16)
pdf1.set_text_color(100, 100, 100)
pdf1.cell(0, 10, "TechNova Solutions", 0, 1, "C")
pdf1.ln(30)
pdf1.set_font("Custom", "", 12)
pdf1.cell(0, 8, "Version 3.2", 0, 1, "C")
pdf1.cell(0, 8, "Date : 15 janvier 2026", 0, 1, "C")
pdf1.cell(0, 8, "Classification : Interne", 0, 1, "C")
pdf1.cell(0, 8, "Responsable : Direction des Systèmes d'Information", 0, 1, "C")

# --- Chapitre 1 ---
pdf1.chapter_title("1", "Introduction et objectifs")

pdf1.section("1.1 Contexte")
pdf1.body("""La présente politique de sécurité des systèmes d'information (PSSI) définit les règles et principes applicables à l'ensemble des collaborateurs, prestataires et partenaires de TechNova Solutions. Elle s'inscrit dans le cadre de la norme ISO 27001 et du règlement général sur la protection des données (RGPD).""")

pdf1.body("""TechNova Solutions est une entreprise spécialisée dans le développement de solutions logicielles pour le secteur bancaire. Avec plus de 450 collaborateurs répartis sur 3 sites (Paris, Lyon, Casablanca), la protection des données clients est un enjeu stratégique majeur.""")

pdf1.section("1.2 Objectifs de la politique")
pdf1.body("Cette politique vise à :")
pdf1.bullet("Garantir la confidentialité, l'intégrité et la disponibilité des données de l'entreprise.")
pdf1.bullet("Prévenir les accès non autorisés et les fuites de données.")
pdf1.bullet("Sensibiliser les collaborateurs aux risques informatiques.")
pdf1.bullet("Assurer la conformité aux obligations légales et réglementaires.")
pdf1.bullet("Mettre en place une culture de la sécurité au sein de l'entreprise.")

pdf1.section("1.3 Champ d'application")
pdf1.body("""Cette politique s'applique à :
- Tous les collaborateurs en CDI, CDD ou stage.
- Les prestataires et sous-traitants ayant accès aux systèmes.
- Tous les équipements (ordinateurs, téléphones, tablettes).
- Tous les systèmes (applications métier, messagerie, cloud).""")

# --- Chapitre 2 ---
pdf1.chapter_title("2", "Gestion des mots de passe")

pdf1.section("2.1 Exigences générales")
pdf1.body("""Les mots de passe constituent la première ligne de défense contre les accès non autorisés. TechNova Solutions impose les exigences suivantes :""")

pdf1.bullet("Longueur minimale : 12 caractères.")
pdf1.bullet("Complexité : au moins une majuscule, une minuscule, un chiffre et un caractère spécial.")
pdf1.bullet("Durée de vie : 90 jours maximum.")
pdf1.bullet("Historique : les 5 derniers mots de passe ne peuvent pas être réutilisés.")
pdf1.bullet("Verrouillage : après 3 tentatives échouées, le compte est verrouillé pendant 30 minutes.")

pdf1.section("2.2 Gestion des mots de passe administrateurs")
pdf1.body("""Les comptes administrateurs (accès root, admin, superuser) sont soumis à des règles renforcées :""")
pdf1.bullet("Longueur minimale : 16 caractères.")
pdf1.bullet("Durée de vie : 30 jours maximum.")
pdf1.bullet("Authentification multifacteur (MFA) obligatoire.")
pdf1.bullet("Stockage dans un coffre-fort numérique (HashiCorp Vault).")
pdf1.bullet("Rotation automatique tous les 30 jours.")

pdf1.section("2.3 Gestion des secrets applicatifs")
pdf1.body("""Les secrets applicatifs (clés API, tokens, certificats) doivent être :
- Stockés dans des variables d'environnement (jamais dans le code source).
- Chiffrés au repos (AES-256).
- Rotatés tous les 6 mois.
- Audités trimestriellement.""")

# --- Chapitre 3 ---
pdf1.chapter_title("3", "Contrôle d'accès et authentification")

pdf1.section("3.1 Principe du moindre privilège")
pdf1.body("""Chaque collaborateur ne doit disposer que des droits strictement nécessaires à l'exercice de ses fonctions. Les droits sont attribués selon le rôle (RBAC - Role-Based Access Control) et revus trimestriellement.""")

pdf1.section("3.2 Authentification multifacteur (MFA)")
pdf1.body("""L'authentification multifacteur est obligatoire pour :
- L'accès aux applications métier (CRM, ERP, outils financiers).
- L'accès aux systèmes d'administration.
- L'accès aux environnements de production.
- L'accès VPN pour le télétravail.

Méthodes acceptées :
- Application mobile (Microsoft Authenticator, Google Authenticator).
- Clé physique (YubiKey) pour les comptes critiques.
- SMS : uniquement en solution de secours.""")

pdf1.section("3.3 Gestion des identités")
pdf1.body("""Les identités sont gérées via Active Directory (AD) et synchronisées avec Azure AD pour les applications cloud. Le processus d'arrivée et de départ est géré automatiquement par le service RH :""")
pdf1.bullet("Arrivée : création du compte dans les 24h, attribution des droits selon le rôle.")
pdf1.bullet("Départ : désactivation immédiate du compte, révocation de tous les accès.")
pdf1.bullet("Mutation : revue des droits dans les 48h.")

# --- Chapitre 4 ---
pdf1.chapter_title("4", "Protection des données")

pdf1.section("4.1 Classification des données")
pdf1.body("""Les données de TechNova Solutions sont classées en 4 catégories :""")

pdf1.set_font("Custom", "B", 10)
pdf1.cell(40, 8, "Catégorie", 1, 0, "C")
pdf1.cell(60, 8, "Description", 1, 0, "C")
pdf1.cell(60, 8, "Protection", 1, 1, "C")
pdf1.set_font("Custom", "", 9)

data = [
    ("Publique", "Communiqués, site web", "Aucune"),
    ("Interne", "Documents de travail", "Chiffrement au repos"),
    ("Confidentielle", "Données clients, RH", "Chiffrement + MFA"),
    ("Secret", "Codes source, clés API", "Chiffrement + coffre-fort"),
]
for cat, desc, prot in data:
    pdf1.cell(40, 7, cat, 1, 0)
    pdf1.cell(60, 7, desc, 1, 0)
    pdf1.cell(60, 7, prot, 1, 1)

pdf1.ln(5)

pdf1.section("4.2 Chiffrement")
pdf1.body("""Toutes les données sensibles sont chiffrées :
- Au repos : AES-256.
- En transit : TLS 1.3 minimum.
- Sauvegardes : chiffrées avec une clé séparée.
- Bases de données : Transparent Data Encryption (TDE).""")

pdf1.section("4.3 Sauvegardes")
pdf1.body("""Les sauvegardes sont effectuées quotidiennement selon la règle 3-2-1 :
- 3 copies des données.
- 2 supports différents.
- 1 copie hors site.

Test de restauration trimestriel obligatoire.""")

# --- Chapitre 5 ---
pdf1.chapter_title("5", "Sécurité des postes de travail")

pdf1.section("5.1 Configuration des postes")
pdf1.body("""Tous les ordinateurs portables et fixes doivent respecter les règles suivantes :""")
pdf1.bullet("Chiffrement du disque dur (BitLocker).")
pdf1.bullet("Antivirus à jour (Microsoft Defender).")
pdf1.bullet("Pare-feu actif.")
pdf1.bullet("Mises à jour automatiques (Windows Update).")
pdf1.bullet("Verrouillage automatique après 5 minutes d'inactivité.")
pdf1.bullet("Interdiction d'installer des logiciels non approuvés.")

pdf1.section("5.2 Télétravail")
pdf1.body("""Le télétravail est autorisé sous conditions :
- Connexion VPN obligatoire.
- Réseau Wi-Fi sécurisé (WPA2 minimum).
- Pas de partage d'écran avec des personnes non autorisées.
- Pas d'utilisation de Wi-Fi public sans VPN.""")

pdf1.section("5.3 Utilisation des supports amovibles")
pdf1.body("""Les clés USB et disques externes sont interdits sauf autorisation explicite de la DSI. Les transferts de données doivent passer par les outils approuvés (SharePoint, OneDrive, SFTP sécurisé).""")

# --- Chapitre 6 ---
pdf1.chapter_title("6", "Gestion des incidents de sécurité")

pdf1.section("6.1 Définition")
pdf1.body("""Un incident de sécurité est tout événement susceptible d'affecter la confidentialité, l'intégrité ou la disponibilité des systèmes d'information. Exemples :""")
pdf1.bullet("Perte ou vol d'un équipement.")
pdf1.bullet("Phishing réussi.")
pdf1.bullet("Accès non autorisé détecté.")
pdf1.bullet("Fuite de données.")
pdf1.bullet("Infection par un ransomware.")

pdf1.section("6.2 Procédure de signalement")
pdf1.body("""En cas d'incident, le collaborateur doit :
1. Ne pas éteindre l'équipement (préserver les preuves).
2. Déconnecter l'équipement du réseau si possible.
3. Contacter immédiatement le SOC (Security Operations Center) : soc@technova.fr ou +33 1 23 45 67 89.
4. Remplir le formulaire d'incident dans les 2 heures.

Le SOC dispose de 4 heures pour qualifier l'incident et 24 heures pour le contenir.""")

pdf1.section("6.3 Escalade")
pdf1.body("""Selon la gravité, l'incident est escaladé :
- Niveau 1 (mineur) : traité par le SOC.
- Niveau 2 (majeur) : notification au RSSI.
- Niveau 3 (critique) : cellule de crise + notification CNIL sous 72h si données personnelles.""")

# --- Chapitre 7 ---
pdf1.chapter_title("7", "Sensibilisation et formation")

pdf1.section("7.1 Formation obligatoire")
pdf1.body("""Tous les collaborateurs doivent suivre :
- Une formation initiale à la sécurité (2 heures) dans les 15 jours suivant l'arrivée.
- Une formation annuelle de rappel (1 heure).
- Des campagnes de phishing simulé tous les trimestres.""")

pdf1.section("7.2 Charte informatique")
pdf1.body("""Chaque collaborateur signe la charte informatique qui rappelle :
- Les règles d'utilisation des ressources informatiques.
- Les sanctions en cas de non-respect.
- Les obligations de confidentialité.""")

pdf1.section("7.3 Sanctions")
pdf1.body("""Le non-respect de cette politique peut entraîner :
- Un avertissement écrit.
- Une suspension d'accès aux systèmes.
- Une procédure disciplinaire.
- Des poursuites pénales en cas d'infraction grave.""")

# --- Chapitre 8 ---
pdf1.chapter_title("8", "Audit et conformité")

pdf1.section("8.1 Audits internes")
pdf1.body("""La DSI réalise des audits internes trimestriels pour vérifier :
- La conformité des configurations.
- La bonne application des droits d'accès.
- La mise à jour des systèmes.
- La qualité des sauvegardes.""")

pdf1.section("8.2 Audits externes")
pdf1.body("""Un audit externe est réalisé annuellement par un cabinet indépendant (ISO 27001, RGPD). Les résultats sont présentés au comité de direction.""")

pdf1.section("8.3 Indicateurs de suivi (KPI)")
pdf1.body("""Les KPI suivis mensuellement sont :
- Nombre d'incidents de sécurité.
- Taux de complétion des formations.
- Nombre de comptes inactifs désactivés.
- Délai moyen de correction des vulnérabilités critiques.
- Taux de réussite aux tests de phishing.""")

pdf1.output("data/documents_a_indexer/politique_securite_technova.pdf")
print("[OK] PDF 1 regenere avec accents + DejaVuSans")
print(f"     Nombre de pages : {pdf1.page_no()}")

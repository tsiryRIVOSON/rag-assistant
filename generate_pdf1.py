# generate_entreprise_pdfs.py
# Genere 2 PDFs realistes pour tester le RAG
import os
from fpdf import FPDF
from datetime import datetime

os.makedirs("data/documents_a_indexer", exist_ok=True)

# =====================================================================
# PDF 1 : Politique de securite IT (8 pages)
# =====================================================================
class PDF1(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, "TechNova Solutions - Politique de Securite IT", 0, 1, "C")
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "C")
    
    def chapter_title(self, num, title):
        self.add_page()
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(30, 58, 138)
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

pdf1 = PDF1()
pdf1.set_auto_page_break(auto=True, margin=20)

# --- Page de garde ---
pdf1.add_page()
pdf1.set_font("Helvetica", "B", 28)
pdf1.set_text_color(30, 58, 138)
pdf1.ln(60)
pdf1.cell(0, 15, "POLITIQUE DE SECURITE", 0, 1, "C")
pdf1.cell(0, 15, "DES SYSTEMES D'INFORMATION", 0, 1, "C")
pdf1.ln(10)
pdf1.set_font("Helvetica", "", 16)
pdf1.set_text_color(100, 100, 100)
pdf1.cell(0, 10, "TechNova Solutions", 0, 1, "C")
pdf1.ln(30)
pdf1.set_font("Helvetica", "", 12)
pdf1.cell(0, 8, "Version 3.2", 0, 1, "C")
pdf1.cell(0, 8, "Date : 15 janvier 2026", 0, 1, "C")
pdf1.cell(0, 8, "Classification : Interne", 0, 1, "C")
pdf1.cell(0, 8, "Responsable : Direction des Systemes d'Information", 0, 1, "C")

# --- Chapitre 1 ---
pdf1.chapter_title("1", "Introduction et objectifs")

pdf1.section("1.1 Contexte")
pdf1.body("""La presente politique de securite des systemes d'information (PSSI) definit les regles et principes applicables a l'ensemble des collaborateurs, prestataires et partenaires de TechNova Solutions. Elle s'inscrit dans le cadre de la norme ISO 27001 et du reglement general sur la protection des donnees (RGPD).""")

pdf1.body("""TechNova Solutions est une entreprise specialisee dans le developpement de solutions logicielles pour le secteur bancaire. Avec plus de 450 collaborateurs repartis sur 3 sites (Paris, Lyon, Casablanca), la protection des donnees clients est un enjeu strategique majeur.""")

pdf1.section("1.2 Objectifs de la politique")
pdf1.body("Cette politique vise a :")
pdf1.bullet("Garantir la confidentialite, l'integrite et la disponibilite des donnees de l'entreprise.")
pdf1.bullet("Prevenir les acces non autorises et les fuites de donnees.")
pdf1.bullet("Sensibiliser les collaborateurs aux risques informatiques.")
pdf1.bullet("Assurer la conformite aux obligations legales et reglementaires.")
pdf1.bullet("Mettre en place une culture de la securite au sein de l'entreprise.")

pdf1.section("1.3 Champ d'application")
pdf1.body("""Cette politique s'applique a :
- Tous les collaborateurs en CDI, CDD ou stage.
- Les prestataires et sous-traitants ayant acces aux systemes.
- Tous les equipements (ordinateurs, telephones, tablettes).
- Tous les systemes (applications metier, messagerie, cloud).""")

# --- Chapitre 2 ---
pdf1.chapter_title("2", "Gestion des mots de passe")

pdf1.section("2.1 Exigences generales")
pdf1.body("""Les mots de passe constituent la premiere ligne de defense contre les acces non autorises. TechNova Solutions impose les exigences suivantes :""")

pdf1.bullet("Longueur minimale : 12 caracteres.")
pdf1.bullet("Complexite : au moins une majuscule, une minuscule, un chiffre et un caractere special.")
pdf1.bullet("Duree de vie : 90 jours maximum.")
pdf1.bullet("Historique : les 5 derniers mots de passe ne peuvent pas etre reutilises.")
pdf1.bullet("Verrouillage : apres 3 tentatives echouees, le compte est verrouille pendant 30 minutes.")

pdf1.section("2.2 Gestion des mots de passe administrateurs")
pdf1.body("""Les comptes administrateurs (acces root, admin, superuser) sont soumis a des regles renforcees :""")
pdf1.bullet("Longueur minimale : 16 caracteres.")
pdf1.bullet("Duree de vie : 30 jours maximum.")
pdf1.bullet("Authentification multifacteur (MFA) obligatoire.")
pdf1.bullet("Stockage dans un coffre-fort numerique (HashiCorp Vault).")
pdf1.bullet("Rotation automatique tous les 30 jours.")

pdf1.section("2.3 Gestion des secrets applicatifs")
pdf1.body("""Les secrets applicatifs (cles API, tokens, certificats) doivent etre :
- Stockes dans des variables d'environnement (jamais dans le code source).
- Chiffres au repos (AES-256).
- Rotates tous les 6 mois.
- Audites trimestriellement.""")

# --- Chapitre 3 ---
pdf1.chapter_title("3", "Controle d'acces et authentification")

pdf1.section("3.1 Principe du moindre privilege")
pdf1.body("""Chaque collaborateur ne doit disposer que des droits strictement necessaires a l'exercice de ses fonctions. Les droits sont attribues selon le role (RBAC - Role-Based Access Control) et revus trimestriellement.""")

pdf1.section("3.2 Authentification multifacteur (MFA)")
pdf1.body("""L'authentification multifacteur est obligatoire pour :
- L'acces aux applications metier (CRM, ERP, outils financiers).
- L'acces aux systemes d'administration.
- L'acces aux environnements de production.
- L'acces VPN pour le teletravail.

Methodes acceptees :
- Application mobile (Microsoft Authenticator, Google Authenticator).
- Cle physique (YubiKey) pour les comptes critiques.
- SMS : uniquement en solution de secours.""")

pdf1.section("3.3 Gestion des identites")
pdf1.body("""Les identites sont gerees via Active Directory (AD) et synchronisees avec Azure AD pour les applications cloud. Le processus d'arrivee et de depart est gere automatiquement par le service RH :""")
pdf1.bullet("Arrivee : creation du compte dans les 24h, attribution des droits selon le role.")
pdf1.bullet("Depart : desactivation immediate du compte, revocation de tous les acces.")
pdf1.bullet("Mutation : revue des droits dans les 48h.")

# --- Chapitre 4 ---
pdf1.chapter_title("4", "Protection des donnees")

pdf1.section("4.1 Classification des donnees")
pdf1.body("""Les donnees de TechNova Solutions sont classees en 4 categories :""")

pdf1.set_font("Helvetica", "B", 10)
pdf1.cell(40, 8, "Categorie", 1, 0, "C")
pdf1.cell(60, 8, "Description", 1, 0, "C")
pdf1.cell(60, 8, "Protection", 1, 1, "C")
pdf1.set_font("Helvetica", "", 9)

data = [
    ("Publique", "Communiques, site web", "Aucune"),
    ("Interne", "Documents de travail", "Chiffrement au repos"),
    ("Confidentielle", "Donnees clients, RH", "Chiffrement + MFA"),
    ("Secret", "Codes source, cles API", "Chiffrement + coffre-fort"),
]
for cat, desc, prot in data:
    pdf1.cell(40, 7, cat, 1, 0)
    pdf1.cell(60, 7, desc, 1, 0)
    pdf1.cell(60, 7, prot, 1, 1)

pdf1.ln(5)

pdf1.section("4.2 Chiffrement")
pdf1.body("""Toutes les donnees sensibles sont chiffrees :
- Au repos : AES-256.
- En transit : TLS 1.3 minimum.
- Sauvegardes : chiffrees avec une cle separee.
- Bases de donnees : Transparent Data Encryption (TDE).""")

pdf1.section("4.3 Sauvegardes")
pdf1.body("""Les sauvegardes sont effectuees quotidiennement selon la regle 3-2-1 :
- 3 copies des donnees.
- 2 supports differents.
- 1 copie hors site.

Test de restauration trimestriel obligatoire.""")

# --- Chapitre 5 ---
pdf1.chapter_title("5", "Securite des postes de travail")

pdf1.section("5.1 Configuration des postes")
pdf1.body("""Tous les ordinateurs portables et fixes doivent respecter les regles suivantes :""")
pdf1.bullet("Chiffrement du disque dur (BitLocker).")
pdf1.bullet("Antivirus a jour (Microsoft Defender).")
pdf1.bullet("Pare-feu actif.")
pdf1.bullet("Mises a jour automatiques (Windows Update).")
pdf1.bullet("Verrouillage automatique apres 5 minutes d'inactivite.")
pdf1.bullet("Interdiction d'installer des logiciels non approuves.")

pdf1.section("5.2 Teletravail")
pdf1.body("""Le teletravail est autorise sous conditions :
- Connexion VPN obligatoire.
- Reseau Wi-Fi securise (WPA2 minimum).
- Pas de partage d'ecran avec des personnes non autorisees.
- Pas d'utilisation de Wi-Fi public sans VPN.""")

pdf1.section("5.3 Utilisation des supports amovibles")
pdf1.body("""Les cles USB et disques externes sont interdits sauf autorisation explicite de la DSI. Les transferts de donnees doivent passer par les outils approuves (SharePoint, OneDrive, SFTP securise).""")

# --- Chapitre 6 ---
pdf1.chapter_title("6", "Gestion des incidents de securite")

pdf1.section("6.1 Definition")
pdf1.body("""Un incident de securite est tout evenement susceptible d'affecter la confidentialite, l'integrite ou la disponibilite des systemes d'information. Exemples :""")
pdf1.bullet("Perte ou vol d'un equipement.")
pdf1.bullet("Phishing reussi.")
pdf1.bullet("Acces non autorise detecte.")
pdf1.bullet("Fuite de donnees.")
pdf1.bullet("Infection par un ransomware.")

pdf1.section("6.2 Procedure de signalement")
pdf1.body("""En cas d'incident, le collaborateur doit :
1. Ne pas eteindre l'equipement (preserver les preuves).
2. Deconnecter l'equipement du reseau si possible.
3. Contacter immediatement le SOC (Security Operations Center) : soc@technova.fr ou +33 1 23 45 67 89.
4. Remplir le formulaire d'incident dans les 2 heures.

Le SOC dispose de 4 heures pour qualifier l'incident et 24 heures pour le contenir.""")

pdf1.section("6.3 Escalade")
pdf1.body("""Selon la gravite, l'incident est escalade :
- Niveau 1 (mineur) : traite par le SOC.
- Niveau 2 (majeur) : notification au RSSI.
- Niveau 3 (critique) : cellule de crise + notification CNIL sous 72h si donnees personnelles.""")

# --- Chapitre 7 ---
pdf1.chapter_title("7", "Sensibilisation et formation")

pdf1.section("7.1 Formation obligatoire")
pdf1.body("""Tous les collaborateurs doivent suivre :
- Une formation initiale a la securite (2 heures) dans les 15 jours suivant l'arrivee.
- Une formation annuelle de rappel (1 heure).
- Des campagnes de phishing simule tous les trimestres.""")

pdf1.section("7.2 Charte informatique")
pdf1.body("""Chaque collaborateur signe la charte informatique qui rappelle :
- Les regles d'utilisation des ressources informatiques.
- Les sanctions en cas de non-respect.
- Les obligations de confidentialite.""")

pdf1.section("7.3 Sanctions")
pdf1.body("""Le non-respect de cette politique peut entrainer :
- Un avertissement ecrit.
- Une suspension d'acces aux systemes.
- Une procedure disciplinaire.
- Des poursuites penales en cas d'infraction grave.""")

# --- Chapitre 8 ---
pdf1.chapter_title("8", "Audit et conformite")

pdf1.section("8.1 Audits internes")
pdf1.body("""La DSI realise des audits internes trimestriels pour verifier :
- La conformite des configurations.
- La bonne application des droits d'acces.
- La mise a jour des systemes.
- La qualite des sauvegardes.""")

pdf1.section("8.2 Audits externes")
pdf1.body("""Un audit externe est realise annuellement par un cabinet independant (ISO 27001, RGPD). Les resultats sont presentes au comite de direction.""")

pdf1.section("8.3 Indicateurs de suivi (KPI)")
pdf1.body("""Les KPI suivis mensuellement sont :
- Nombre d'incidents de securite.
- Taux de completion des formations.
- Nombre de comptes inactifs desactives.
- Delai moyen de correction des vulnerabilites critiques.
- Taux de reussite aux tests de phishing.""")

pdf1.output("data/documents_a_indexer/politique_securite_technova.pdf")
print("[OK] PDF 1 cree : politique_securite_technova.pdf")
print(f"     Nombre de pages : {pdf1.page_no()}")

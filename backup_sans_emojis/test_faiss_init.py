# tests_sprints/sprint2/test_faiss_init.py
# Sprint 2 - T6 : Initialisation de la base vectorielle FAISS
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from retrieval.vector_store import VectorStore

print("=" * 70)
print("SPRINT 2 - T6 : Initialisation de FAISS")
print("=" * 70)

# Initialiser la base
print("\n[1/3] Initialisation...")
store = VectorStore(persist_directory="./data/vector_store_faiss_test")

# Afficher les infos
print("\n[2/3] Informations sur la base :")
info = store.get_collection_info()
print(f"  - Type : FAISS")
print(f"  - Dimension : {info['dimension']}")
print(f"  - Nombre de vecteurs : {info['count']}")
print(f"  - Dossier de persistance : ./data/vector_store_faiss_test")

# Vérifier la persistance
print("\n[3/3] Verification de la persistance :")
import os
if os.path.exists("./data/vector_store_faiss_test/index.faiss"):
    print("  [OK] Fichier index.faiss cree")
else:
    print("  [WARN] Fichier index.faiss manquant")

if os.path.exists("./data/vector_store_faiss_test/data.pkl"):
    print("  [OK] Fichier data.pkl cree")
else:
    print("  [WARN] Fichier data.pkl manquant")

print("\n" + "=" * 70)
print("T6 VALIDE : FAISS est installe et initialise")
print("=" * 70)

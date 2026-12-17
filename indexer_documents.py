# indexer_documents.py
# Script à lancer dans le terminal : python indexer_documents.py
import sys
import os
import gc
import glob

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore

def main():
    abs_path = os.path.abspath("data/documents_a_indexer")
    os.makedirs(abs_path, exist_ok=True)
    
    pdfs = glob.glob(os.path.join(abs_path, "*.pdf"))
    
    if not pdfs:
        print("❌ Aucun PDF trouvé dans data/documents_a_indexer/")
        print("   Copie tes PDFs dans ce dossier et relance.")
        return
    
    print(f"📚 {len(pdfs)} fichier(s) à indexer\n")
    
    # Charger les composants UNE SEULE FOIS
    print("⏳ Chargement du modèle d'embedding (10-20s)...")
    dp = DocumentProcessor()
    ch = IntelligentChunker()
    emb = EmbeddingGenerator()
    vs = VectorStore()
    print("✅ Composants prêts\n")
    
    success = 0
    errors = 0
    
    for i, pdf_path in enumerate(pdfs):
        file_name = os.path.basename(pdf_path)
        print(f"[{i+1}/{len(pdfs)}] Traitement : {file_name}")
        
        try:
            with open(pdf_path, 'rb') as f:
                text = dp.extract_text(f)
            print(f"   ├─ Texte extrait : {len(text)} caractères")
            
            chunks = ch.chunk_text(text, method="semantic", max_chunks=500)
            texts = [c["text"] for c in chunks]
            print(f"   ├─ {len(chunks)} chunks créés")
            
            embeddings = emb.generate(texts, show_progress=False)
            print(f"   ├─ Embeddings générés : {len(embeddings)} vecteurs")
            
            metadata = [{"name": file_name, "source": file_name} for _ in texts]
            result = vs.add(embeddings, texts, metadata)
            
            if result:
                print(f"   └─ ✅ Indexé avec succès\n")
                success += 1
            else:
                print(f"   └─ ⚠️ Déjà indexé (ignoré)\n")
            
            del text, chunks, texts, embeddings, metadata
            gc.collect()
            
        except Exception as e:
            import traceback
            print(f"   └─ ❌ ERREUR : {type(e).__name__}: {e}")
            traceback.print_exc()
            print()
            errors += 1
    
    print("=" * 50)
    print(f"✅ {success} succès  |  ❌ {errors} erreurs")
    print("=" * 50)
    print("\nTu peux maintenant ouvrir Streamlit : streamlit run src/ui/app.py")

if __name__ == "__main__":
    main()

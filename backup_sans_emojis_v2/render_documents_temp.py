def render_documents():
    st.title("[DOC] Gestion des Documents")
    st.caption("Déposez vos fichiers dans le dossier, puis cliquez sur 'Indexer'")
    
    abs_path = os.path.abspath("data/documents_a_indexer")
    os.makedirs(abs_path, exist_ok=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### [UPLOAD] Importer")
        st.info(f"**Dossier cible :**\n\n`{abs_path}`")
        
        if st.button("[DOSSIER] Ouvrir le dossier"):
            os.startfile(abs_path)
        
        st.markdown("---")
        
        # Liste des PDFs
        pdfs = glob.glob(os.path.join(abs_path, "*.pdf"))
        st.write(f"**{len(pdfs)} fichier(s) PDF trouvé(s)**")
        for p in pdfs:
            st.write(f"- {os.path.basename(p)}")
        
        st.markdown("---")
        
        # [OK] BOUTON D'INDEXATION AVEC SPINNER ET GESTION D'ÉTAT
        if st.button("[RUN] Indexer les documents", type="primary", key="btn_index"):
            if not pdfs:
                st.warning("Aucun fichier PDF trouvé.")
            else:
                # On affiche un spinner explicite
                status_text = st.empty()
                status_text.info("Chargement du modèle d'IA en cours (peut prendre 10-20 secondes)...")
                
                success_count = 0
                error_count = 0
                
                for i, pdf_path in enumerate(pdfs):
                    file_name = os.path.basename(pdf_path)
                    status_text.info(f"Traitement {i+1}/{len(pdfs)} : {file_name}...")
                    
                    try:
                        with open(pdf_path, 'rb') as f:
                            text = get_doc_processor().extract_text(f)
                        
                        chunks = get_chunker().chunk_text(text, method="semantic", max_chunks=500)
                        texts = [chunk["text"] for chunk in chunks]
                        
                        # C'est ici que le modèle d'embedding se charge (long)
                        embeddings = get_embedder().generate(texts)
                        
                        metadata = [{"name": file_name, "source": file_name} for _ in texts]
                        success = get_vector_store().add(embeddings, texts, metadata)
                        
                        if success:
                            success_count += 1
                        else:
                            st.warning(f"[WARN] {file_name} existe déjà.")
                        
                        del text, chunks, texts, embeddings, metadata
                        gc.collect()
                        
                    except Exception as e:
                        st.error(f"[ERREUR] Erreur {file_name}: {type(e).__name__}: {e}")
                        error_count += 1
                
                # [OK] Message final
                status_text.empty()
                if success_count > 0:
                    st.success(f"[OK] {success_count} document(s) indexé(s) avec succès !")
                    st.balloons()  # Petite animation de succès
                if error_count > 0:
                    st.error(f"[ERREUR] {error_count} erreur(s) lors de l'indexation.")
                
    with col2:
        st.markdown("###  Documents Indexés")
        docs = get_vector_store().list_documents()
        seen = set()
        unique_docs = []
        for doc in docs:
            if doc['name'] not in seen:
                seen.add(doc['name'])
                unique_docs.append(doc['name'])
        
        if unique_docs:
            for idx, doc_name in enumerate(unique_docs):
                col_doc, col_btn = st.columns([4, 1])
                with col_doc:
                    st.markdown(f"[DOC] **{doc_name}**")
                with col_btn:
                    if st.button("️", key=f"del_doc_{idx}"):
                        if get_vector_store().delete_document(doc_name):
                            # [OK] On utilise un callback pour rafraichir sans crasher
                            st.rerun()
                        else:
                            st.error("Erreur")
        else:
            st.info("Aucun document indexé.")

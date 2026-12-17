# src/ui/app.py - Version Finale avec navigation en sidebar
import streamlit as st
import sys
import os
import gc
import time
import subprocess
from datetime import datetime
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.document_processor import DocumentProcessor
from core.chunking import IntelligentChunker
from core.embeddings import EmbeddingGenerator
from retrieval.vector_store import VectorStore
from retrieval.hybrid_search import HybridSearch
from llm.ollama_client import OllamaClient
from llm.prompt_templates import PromptTemplates
from llm.guardrails import SecurityGuardrails
from llm.memory import ConversationMemory
from evaluation.ragas_evaluator import RagasEvaluator

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False

# ==================== CONFIG ====================
st.set_page_config(page_title="RAG Assistant Pro", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

# === AUTHENTIFICATION ===
from ui.login import render_login

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    render_login()
    st.stop()   # ← arrête l'exécution du reste de l'app

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2rem; border-radius: 16px; color: white; margin-bottom: 2rem;
    }
    .main-header h1 { color: white; margin: 0; font-size: 2rem; }
    .main-header p { color: rgba(255,255,255,0.85); margin: 0.5rem 0 0 0; }
    div[data-testid="stMetric"] {
        background: #ffffff; padding: 1.2rem; border-radius: 12px;
        border: 1px solid #e5e7eb; box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    div[data-testid="stMetricValue"] { color: #111827 !important; font-weight: 700; }
    div[data-testid="stButton"] > button[kind="secondary"]:has-text("Supprimer") {
        background-color: #fee2e2 !important; color: #dc2626 !important; border: 1.5px solid #fca5a5 !important;
    }
    div[data-testid="stButton"] > button[kind="secondary"]:has-text("Supprimer"):hover {
        background-color: #dc2626 !important; color: white !important;
    }
    .stChatFloatingInputContainer { bottom: 20px; }
    
    /* Style pour les boutons de la sidebar */
    [data-testid="stSidebar"] button {
        text-align: left;
        padding-left: 1rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== DÉTECTION DYNAMIQUE ====================
@st.cache_resource(show_spinner=False)
def get_available_models():
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True, text=True, timeout=10,
        )
        lines = result.stdout.strip().split("\n")[1:]
        models = []
        for line in lines:
            if line.strip():
                parts = line.split()
                if parts:
                    model_name = parts[0]
                    if model_name.endswith(":latest"):
                        model_name = model_name.replace(":latest", "")
                    models.append(model_name)
        return models if models else ["phi3"]
    except Exception:
        return ["phi3"]


# ==================== CACHE DES COMPOSANTS ====================
@st.cache_resource(show_spinner="Chargement des modèles...")
def get_components():
    vs = VectorStore()
    ollama_client = OllamaClient(model_name="phi3")
    return {
        "doc_processor": DocumentProcessor(),
        "embedder": EmbeddingGenerator(),
        "vector_store": vs,
        "hybrid_search": HybridSearch(vs),
        "ollama": ollama_client,
        "prompts": PromptTemplates(),
        "evaluator": RagasEvaluator(
            ollama_client=ollama_client,
            judge_model="qwen2.5:0.5b",
        ),
        "guardrails": SecurityGuardrails(),
        "memory": ConversationMemory(max_messages=10),
    }

@st.cache_resource(show_spinner="Chargement du modèle d'embedding...")
def get_embedder():
    """Chargé uniquement au premier usage (indexation ou chat)."""
    from core.embeddings import EmbeddingGenerator
    return EmbeddingGenerator()

# ==================== INITIALISATION (ORDRE STRICT) ====================
# 1. Composants (dépend de Ollama)
comps = get_components()

# 2. Liste des modèles (dépend de Ollama)
available_models = get_available_models()

# 3. Session state (dépend de available_models)
if "messages" not in st.session_state:
    st.session_state.messages = []
if "eval_history" not in st.session_state:
    st.session_state.eval_history = []
if "current_model" not in st.session_state:
    st.session_state.current_model = available_models[0] if available_models else "phi3"
if "menu" not in st.session_state:
    st.session_state.menu = "Tableau de bord"


# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown(f"👤 Connecté : **{st.session_state.username}**")
    if st.button("🚪 Se déconnecter", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
    # --- NAVIGATION ---
    st.markdown("### 📊 Navigation")
    
    if st.button("Tableau de bord", use_container_width=True):
        st.session_state.menu = "Tableau de bord"
    if st.button("Documents", use_container_width=True):
        st.session_state.menu = "Documents"
    if st.button("Chat", use_container_width=True):
        st.session_state.menu = "Chat"
    if st.button("Évaluation", use_container_width=True):
        st.session_state.menu = "Évaluation"
    
    st.markdown("---")

    # --- CONFIGURATION ---
    st.markdown("### ⚙️ Configuration")
    
    model_choice = st.selectbox(
        "Modèle LLM",
        available_models,
        index=available_models.index(st.session_state.current_model) if st.session_state.current_model in available_models else 0,
        help="Modèles détectés dans Ollama"
    )
    
    if comps["ollama"].model_name != model_choice:
        comps["ollama"].change_model(model_choice)
        st.session_state.current_model = model_choice
    
    st.markdown("### ⚡ Mode de génération")
    mode = st.radio(
        "Mode",
        ["Rapide", "Qualité"],
        help="Rapide = réponses courtes (5-15s) | Qualité = réponses complètes (60-90s)"
    )
    
    if mode == "Rapide":
        num_predict = 128
        k_chunks = 3
    else:
        num_predict = 256
        k_chunks = 8
    
    temperature = st.slider("Température", 0.0, 1.0, 0.7, 0.1)
    
    st.markdown("---")
    st.markdown("### 🛠️ Paramètres d'indexation")
    chunk_method = st.selectbox("Méthode", ["semantic", "fixed", "paragraph"])
    max_chunks = st.number_input("Max chunks", min_value=10, max_value=2000, value=500, step=10, help="10 à 2000")
    max_chunk_size = st.number_input("Taille chunk (caractères)", min_value=128, max_value=2048, value=512, step=64, help="128 à 2048")
    chunk_overlap = st.number_input("Chevauchement (caractères)", min_value=0, max_value=256, value=50, step=10, help="0 à 256")
    
    st.markdown("---")
    st.markdown("### 🛡️ Sécurité")
    st.success("Guardrails actifs")
    st.caption("Prompt injection • Données sensibles • Hors-sujet")
    
    st.markdown("---")
    st.markdown("### 🧠 Mémoire")
    st.info(f"{len(comps['memory'].messages)} messages en mémoire")
    if st.button("🗑️ Effacer l'historique", use_container_width=True):
        comps["memory"].clear()
        st.session_state.messages = []
        st.success("Historique effacé")
        st.rerun()
    
    st.markdown("---")
    st.success(f"🟢 {model_choice} • {mode}")

# ==================== HEADER ====================
st.markdown("""
<div class="main-header">
    <h1>RAG Assistant Pro</h1>
    <p>Assistant RAG intelligent avec recherche hybride, guardrails et mémoire</p>
</div>
""", unsafe_allow_html=True)

# ==================== CONTENU PRINCIPAL ====================

# ===== PAGE 1 : DASHBOARD =====
if st.session_state.menu == "Tableau de bord":
    docs = comps["vector_store"].list_documents()
    unique_docs = set(d["name"] for d in docs)
    nb_docs = len(unique_docs)
    nb_chunks = len(comps["vector_store"].texts)
    
    eval_history = st.session_state.eval_history
    nb_queries = len(eval_history)
    if nb_queries > 0:
        avg_faith = np.mean([e["faithfulness"] for e in eval_history])
        avg_relev = np.mean([e["relevance"] for e in eval_history])
        avg_hallu = np.mean([e["hallucination"] for e in eval_history])
    else:
        avg_faith = avg_relev = avg_hallu = 0.0

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("Documents indexés", f"{nb_docs:,}", f"{len(docs)} chunks")
    with col2: st.metric("Chunks en base", f"{nb_chunks:,}")
    with col3: st.metric("Requêtes évaluées", f"{nb_queries:,}")
    with col4: st.metric("Hallucination moy.", f"{avg_hallu:.2%}", delta=f"{avg_faith:.1%} fidélité" if nb_queries else None)

    st.markdown("---")
    st.markdown("### 📈 Évolution des performances")
    
    if nb_queries > 0:
        df_eval = pd.DataFrame(eval_history)
        df_eval["timestamp"] = pd.to_datetime(df_eval["timestamp"])
        
        fig = px.line(
            df_eval, x="timestamp", y=["faithfulness", "relevance", "hallucination"],
            title="Évolution des métriques RAG",
            labels={"value": "Score", "variable": "Métrique", "timestamp": "Date"},
            color_discrete_map={"faithfulness": "#10b981", "relevance": "#3b82f6", "hallucination": "#ef4444"}
        )
        fig.update_traces(
            hovertemplate="<b>%{y:.2%}</b><br>%{x|%d/%m/%Y %H:%M}<extra></extra>",
            line=dict(width=3),
            mode="lines+markers"
        )
        fig.update_layout(
            hovermode="x unified",
            plot_bgcolor="white", paper_bgcolor="white",
            legend=dict(orientation="h", yanchor="bottom", y=1.02)
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("💡 Lancez des requêtes dans le Chat pour voir apparaître les métriques ici.")

# ===== PAGE 2 : DOCUMENTS =====
elif st.session_state.menu == "Documents":
    
    # 1. Section Importer (pleine largeur)
    st.markdown("### 📤 Importer")
    uploaded_files = st.file_uploader("PDFs", type=['pdf'], accept_multiple_files=True, label_visibility="collapsed")
    
    if uploaded_files:
        for file in uploaded_files:
            with st.expander(f"📄 {file.name} ({file.size/1024:.1f} Ko)"):
                file.seek(0)
                text = comps["doc_processor"].extract_text(file)
                st.markdown(f"**Caractères :** `{len(text):,}`")
                st.code(text[:500] + ("..." if len(text)>500 else ""), language="text")

        if st.button("🚀 Lancer l'indexation", type="primary", use_container_width=True):
            st.markdown("---")
            st.markdown("### 📊 Détail de l'indexation")
            
            progress = st.progress(0)
            status = st.empty()
            success_count = 0
            
            for i, file in enumerate(uploaded_files):
                status.info(f"Traitement {i+1}/{len(uploaded_files)} : {file.name}")
                try:
                    file.seek(0)
                    text = comps["doc_processor"].extract_text(file)
                    
                    chunker = IntelligentChunker(
                        max_chunk_size=max_chunk_size,
                        chunk_overlap=chunk_overlap
                    )
                    chunks = chunker.chunk_text(text, method=chunk_method, max_chunks=max_chunks)
                    texts = [c["text"] for c in chunks]
                    
                    with st.spinner(f"🧠 Génération des embeddings ({len(texts)} chunks)..."):
                        embeddings = get_embedder().generate(texts) # Utilisation du lazy loading
                        
                    metadata = [{"name": file.name, "source": file.name} for _ in texts]
                    comps["vector_store"].add(embeddings, texts, metadata)
                    st.success(f"✅ {file.name} indexé ({len(chunks)} chunks)")
                    success_count += 1
                    
                    del text, chunks, texts, embeddings, metadata
                    gc.collect()
                except Exception as e:
                    st.error(f"❌ Erreur sur {file.name} : {type(e).__name__}: {e}")
                
                progress.progress((i + 1) / len(uploaded_files))
            
            status.empty()
            if success_count > 0:
                st.balloons()

    # 2. Section Documents indexés (en dessous)
    st.markdown("---")
    st.markdown("### 📚 Documents indexés")
    
    docs = comps["vector_store"].list_documents()
    unique_docs = list(set(d['name'] for d in docs))
    
    if not unique_docs:
        st.info("Aucun document indexé pour le moment.")
    else:
        # Pour chaque document, on crée une ligne avec le nom à gauche et le bouton à droite
        for idx, doc_name in enumerate(unique_docs):
            # Création de colonnes : le nom prend beaucoup de place, le bouton juste ce qu'il faut
            col_doc, col_btn = st.columns([8, 1]) 
            
            with col_doc:
                st.markdown(f"📄 **{doc_name}**")
            with col_btn:
                # Le bouton est bien aligné à droite
                if st.button("supprimer", key=f"del_{idx}", help="Supprimer ce document"):
                    if comps["vector_store"].delete_document(doc_name):
                        st.success(f"{doc_name} supprimé.")
                        st.rerun()

# ===== PAGE 3 : CHAT =====
elif st.session_state.menu == "Chat":
    if not st.session_state.messages:
        st.info("👋 Posez votre première question sur vos documents.")
    
    for msg in st.session_state.messages:
        if msg.get("pending"):
            continue
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("metrics"):
                m = msg["metrics"]
                st.caption(f"📊 Fidélité: {m['faithfulness']:.2%} • Pertinence: {m['relevance']:.2%} • Hallucination: {m['hallucination']:.2%}")
            if msg.get("elapsed"):
                st.caption(f"⏱️ Temps de réponse : {msg['elapsed']:.1f}s")
            if msg.get("blocked"):
                st.warning(f"🛡️ Requête bloquée par les guardrails")
    
    if prompt := st.chat_input("Posez votre question..."):
        is_valid, reason_type, reason = comps["guardrails"].validate_input(prompt)
        if not is_valid:
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"🛡️ **Requête bloquée** ({reason_type}) : {reason}",
                "blocked": True,
                "pending": False
            })
            st.error(f"🛡️ Requête bloquée ({reason_type}) : {reason}")
            st.rerun()
        
        has_sensitive, types = comps["guardrails"].check_sensitive_data(prompt)
        if has_sensitive:
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"🛡️ **Données sensibles détectées** : {', '.join(types)}. Requête bloquée par sécurité.",
                "blocked": True,
                "pending": False
            })
            st.error(f"🛡️ Données sensibles : {', '.join(types)}")
            st.rerun()
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        comps["memory"].add_user_message(prompt)
        history_context = comps["memory"].get_context_for_llm(last_n=4)
        
        with st.chat_message("assistant"):
            start_time = time.time()
            with st.spinner(f"🤖 {model_choice} analyse les documents..."):
                # 1. Recherche (comme avant)
                embedder = get_embedder()
                query_embedding = embedder.generate_single(prompt)
                raw_context = comps["hybrid_search"].search(prompt, query_embedding, k=k_chunks)
                context = [doc["text"] for doc in raw_context]
                
                # 2. Préparation du template
                template = comps["prompts"].get_template("rag").copy()
                if history_context:
                    template["user"] = history_context + "\n\n" + template["user"]
                
                # 3. LE STREAMING (Remplace l'ancien generate et st.markdown)
                response = st.write_stream(
                    comps["ollama"].generate_stream(
                        prompt, context, template, temperature=temperature
                    )
                )
                
                elapsed = time.time() - start_time
                
                # 4. Évaluation (comme avant)
                metrics = comps["evaluator"].evaluate(prompt, response, context)
                st.caption(f"📊 Fidélité: {metrics['faithfulness']:.2%} • Pertinence: {metrics['relevance']:.2%} • Hallucination: {metrics['hallucination']:.2%}")
                st.caption(f"⏱️ Temps de réponse : {elapsed:.1f}s")

        st.session_state.messages.append({
            "role": "assistant",
            "content": response,
            "metrics": metrics,
            "pending": False,
            "elapsed": elapsed
        })
        
        st.session_state.eval_history.append({
            "timestamp": datetime.now().isoformat(),
            "question": prompt,
            "faithfulness": metrics["faithfulness"],
            "relevance": metrics["relevance"],
            "hallucination": metrics["hallucination"],
            "elapsed": elapsed,
        })

# ===== PAGE 4 : ÉVALUATION =====
elif st.session_state.menu == "Évaluation":
    col1, col2 = st.columns([2, 1], gap="large")
    
    with col1:
        st.markdown("### 🔬 Analyse Ragas")
        if st.session_state.eval_history:
            df = pd.DataFrame(st.session_state.eval_history)
            st.dataframe(df[["question", "faithfulness", "relevance", "hallucination"]], use_container_width=True, hide_index=True)
            
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=[
                    df["faithfulness"].mean(),
                    df["relevance"].mean(),
                    1 - df["hallucination"].mean(),
                    df["faithfulness"].mean() * 0.9,
                ],
                theta=["Fidélité", "Pertinence", "Absence d'hallucination", "Contextualisation"],
                fill="toself", name="Performance RAG",
                line_color="#3b82f6", fillcolor="rgba(59, 130, 246, 0.25)",
                hovertemplate="<b>%{theta}</b><br>Score: %{r:.2%}<extra></extra>"
            ))
            fig.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 1], tickformat=".0%")),
                showlegend=False, margin=dict(l=40, r=40, t=40, b=40),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Aucune évaluation. Allez dans le Chat pour générer des données.")

    with col2:
        st.markdown("### 📊 Métriques moyennes")
        if st.session_state.eval_history:
            df = pd.DataFrame(st.session_state.eval_history)
            st.metric("Fidélité", f"{df['faithfulness'].mean():.1%}")
            st.metric("Pertinence", f"{df['relevance'].mean():.1%}")
            st.metric("Hallucination", f"{df['hallucination'].mean():.1%}")
            st.metric("Requêtes", f"{len(df)}")
        
        st.markdown("---")
        st.markdown("### 📥 Exporter")
        
        if st.session_state.eval_history:
            csv = pd.DataFrame(st.session_state.eval_history).to_csv(index=False).encode("utf-8")
            st.download_button("📄 Télécharger CSV", csv, "evaluations_rag.csv", "text/csv", use_container_width=True)
            
            if FPDF_AVAILABLE:
                if st.button("📑 Générer le rapport PDF", use_container_width=True):
                    pdf = FPDF()
                    pdf.add_page()
                    pdf.set_font("Helvetica", "B", 20)
                    pdf.cell(0, 10, "Rapport d'evaluation RAG", ln=True, align="C")
                    pdf.set_font("Helvetica", "", 12)
                    pdf.cell(0, 10, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}", ln=True, align="C")
                    pdf.ln(10)
                    
                    pdf.set_font("Helvetica", "B", 14)
                    pdf.cell(0, 10, "Resume", ln=True)
                    pdf.set_font("Helvetica", "", 11)
                    df = pd.DataFrame(st.session_state.eval_history)
                    pdf.cell(0, 7, f"Nombre de requetes : {len(df)}", ln=True)
                    pdf.cell(0, 7, f"Fidelite moyenne : {df['faithfulness'].mean():.2%}", ln=True)
                    pdf.cell(0, 7, f"Pertinence moyenne : {df['relevance'].mean():.2%}", ln=True)
                    pdf.cell(0, 7, f"Taux d'hallucination moyen : {df['hallucination'].mean():.2%}", ln=True)
                    pdf.ln(10)
                    
                    pdf.set_font("Helvetica", "B", 14)
                    pdf.cell(0, 10, "Details des requetes", ln=True)
                    pdf.set_font("Helvetica", "", 9)
                    for i, row in df.iterrows():
                        pdf.ln(4)
                        pdf.set_font("Helvetica", "B", 10)
                        q = row['question'][:80] + ('...' if len(row['question']) > 80 else '')
                        pdf.multi_cell(0, 5, f"Q{i+1}: {q}")
                        pdf.set_font("Helvetica", "", 9)
                        pdf.cell(0, 5, f"  Fidelite: {row['faithfulness']:.2%} | Pertinence: {row['relevance']:.2%} | Hallucination: {row['hallucination']:.2%}", ln=True)
                    
                    pdf_bytes = bytes(pdf.output(dest="S"))
                    st.download_button("📥 Télécharger le PDF", pdf_bytes, "rapport_rag.pdf", "application/pdf", use_container_width=True)
            else:
                st.caption("⚠️ Installez `fpdf2` pour l'export PDF : `pip install fpdf2`")

# src/ui/login.py
import streamlit as st
from auth.auth import authenticate


def render_login():
    """Affiche la page de login. Retourne True si authentifié."""
    # CSS pour centrer le formulaire
    st.markdown("""
    <style>
        .login-container {
            max-width: 400px;
            margin: 5rem auto;
            padding: 2rem;
            border-radius: 16px;
            background: #ffffff;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        }
        .login-title {
            text-align: center;
            font-size: 1.8rem;
            font-weight: 700;
            color: #1e3a8a;
            margin-bottom: 0.5rem;
        }
        .login-subtitle {
            text-align: center;
            color: #6b7280;
            margin-bottom: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown('<div class="login-title">🔐 RAG Assistant</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-subtitle">Connectez-vous pour accéder à l\'application</div>', unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("Nom d'utilisateur", placeholder="admin")
            password = st.text_input("Mot de passe", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Se connecter", use_container_width=True, type="primary")

            if submitted:
                if authenticate(username, password):
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.success("✅ Connexion réussie")
                    st.rerun()
                else:
                    st.error("❌ Nom d'utilisateur ou mot de passe incorrect")

        st.caption("💡 Identifiants par défaut : `admin` / `admin`")
        return st.session_state.get("authenticated", False)
# src/auth/auth.py
import json
import os
import bcrypt

USERS_FILE = "data/users.json"

def _load_users() -> dict:
    """Charge les utilisateurs depuis le fichier JSON."""
    if not os.path.exists(USERS_FILE):
        # Créer un utilisateur par défaut (admin / admin)
        default_users = {
            "admin": bcrypt.hashpw("admin".encode(), bcrypt.gensalt()).decode()
        }
        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(default_users, f, indent=2)
        return default_users
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def authenticate(username: str, password: str) -> bool:
    """Vérifie les identifiants."""
    users = _load_users()
    if username not in users:
        return False
    return bcrypt.checkpw(password.encode(), users[username].encode())


def add_user(username: str, password: str) -> bool:
    """Ajoute un utilisateur (admin seulement)."""
    users = _load_users()
    if username in users:
        return False
    users[username] = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)
    return True
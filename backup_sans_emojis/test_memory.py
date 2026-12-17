# tests_sprints/sprint4/test_memory.py
# Sprint 4 - T4 : Test de la mémoire conversationnelle
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))

from llm.memory import ConversationMemory

print("=" * 70)
print("SPRINT 4 - TEST DE LA MÉMOIRE CONVERSATIONNELLE")
print("=" * 70)

# Test 1 : Ajout de messages
print("\n[1/4] Ajout de messages :")
memory = ConversationMemory(max_messages=10)

memory.add_user_message("Quel est le chiffre d'affaires 2025 ?")
memory.add_assistant_message("Le chiffre d'affaires 2025 est de 48,3 M€.", sources=[{"name": "rapport_financier.pdf", "chunk": 2}])
memory.add_user_message("Et en 2024 ?")
memory.add_assistant_message("En 2024, le chiffre d'affaires était de 40,7 M€.")

print(f"  {len(memory.messages)} messages en mémoire")

# Test 2 : Récupération de l'historique
print("\n[2/4] Historique complet :")
for i, msg in enumerate(memory.get_history()):
    role = "USER" if msg["role"] == "user" else "ASSISTANT"
    print(f"  [{role}] {msg['content'][:60]}...")

# Test 3 : Formatage pour le LLM
print("\n[3/4] Contexte formaté pour le LLM :")
context = memory.get_context_for_llm(last_n=4)
print(context[:500] + "..." if len(context) > 500 else context)

# Test 4 : Fenêtre glissante
print("\n[4/4] Test de la fenêtre glissante (max 3 messages) :")
memory_small = ConversationMemory(max_messages=3)
for i in range(10):
    memory_small.add_user_message(f"Message {i+1}")

print(f"  {len(memory_small.messages)} messages conservés (max 3)")
print(f"  Dernier message : {memory_small.messages[-1]['content']}")

print("\n" + "=" * 70)
print("TEST TERMINE")
print("=" * 70)

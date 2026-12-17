# tests_sprints/sprint3/test_qwen_simple.py
import sys
import os

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
from llm.ollama_client import OllamaClient

client = OllamaClient(model_name="qwen:0.5b")

tests = [
    ("Dis bonjour en 1 mot.", ""),
    ("Quelle est la capitale de la France ? Reponds en 1 mot.", ""),
    ("Reponds UNIQUEMENT par 'OUI' ou 'NON'. Est-ce que 2+2=4 ?", ""),
]

for prompt, _ in tests:
    print(f"\nQuestion : {prompt}")
    print(f"Reponse  : {client.generate(prompt, [], {'system': '', 'user': '{question}'}, temperature=0.1)}")

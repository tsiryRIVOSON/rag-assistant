"""A executer une fois apres creation du venv : python setup_nltk.py"""
import nltk

for resource in ["punkt_tab", "punkt", "stopwords", "wordnet", "omw-1.4"]:
    print(f"Telechargement {resource}...")
    nltk.download(resource, quiet=True)

print("NLTK data pretes.")

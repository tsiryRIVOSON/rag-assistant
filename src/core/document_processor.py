# src/core/document_processor.py
import pypdf
from langchain_text_splitters import RecursiveCharacterTextSplitter  # CHANGEMENT ICI
import io

class DocumentProcessor:
    """Extraction et traitement des documents"""
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
    
    def extract_text(self, file) -> str:
        """Extrait le texte d'un PDF"""
        pdf_reader = pypdf.PdfReader(io.BytesIO(file.read()))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    
    def extract_from_path(self, filepath: str) -> str:
        """Extrait le texte d'un fichier local"""
        with open(filepath, 'rb') as f:
            return self.extract_text(f)
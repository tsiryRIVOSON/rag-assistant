# src/core/chunking.py
import re
from typing import List, Dict


class IntelligentChunker:
    """Découpage intelligent avec gestion de la mémoire"""
    
    def __init__(self, max_chunk_size: int = 512, chunk_overlap: int = 50):
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
        self.semantic_boundaries = [
            r'\n\s*\n',
            r'\.\s+[A-Z]',
            r'[;:]',
        ]
    
    def chunk_text(self, text: str, method: str = "fixed", max_chunks: int = 1000) -> List[Dict]:
        """Découpe le texte en chunks avec gestion de la mémoire"""
        if len(text) > 1000000:
            text = text[:1000000]
            print(f"[WARN] Texte tronqué à 1M caractères")
        
        if method == "semantic":
            return self._semantic_chunking(text)
        elif method == "paragraph":
            return self._paragraph_chunking(text)
        else:
            return self._fixed_chunking(text, max_chunks)
    
    def _fixed_chunking(self, text: str, max_chunks: int = 1000) -> List[Dict]:
        """
        Découpage fixe SANS recherche de fin de phrase.
        Plus prévisible mathématiquement.
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length and len(chunks) < max_chunks:
            end = min(start + self.max_chunk_size, text_length)
            
            chunks.append({
                "text": text[start:end],
                "length": end - start,
                "metadata": {
                    "start": start,
                    "end": end,
                    "type": "fixed"
                }
            })
            
            # [OK] CORRECTIF : si on a atteint la fin du texte, on s'arrête
            if end >= text_length:
                break
            
            # Avancer de (chunk_size - overlap)
            next_start = end - self.chunk_overlap
            if next_start <= start:
                next_start = start + 1
            start = next_start
        
        return chunks
    
    def _semantic_chunking(self, text: str) -> List[Dict]:
        """Découpage sémantique par phrases"""
        try:
            from nltk.tokenize import sent_tokenize
            sentences = sent_tokenize(text)
        except ImportError:
            sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        current_length = 0
        
        for sentence in sentences:
            if current_length + len(sentence) > self.max_chunk_size:
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "length": current_length,
                        "metadata": {"type": "semantic"}
                    })
                current_chunk = sentence
                current_length = len(sentence)
            else:
                current_chunk += " " + sentence
                current_length += len(sentence)
        
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "length": current_length,
                "metadata": {"type": "semantic"}
            })
        
        return chunks
    
    def _paragraph_chunking(self, text: str) -> List[Dict]:
        """Découpage par paragraphes"""
        paragraphs = text.split('\n\n')
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            if len(current_chunk) + len(paragraph) > self.max_chunk_size:
                if current_chunk:
                    chunks.append({
                        "text": current_chunk.strip(),
                        "length": len(current_chunk),
                        "metadata": {"type": "paragraph", "index": len(chunks)}
                    })
                current_chunk = paragraph
            else:
                current_chunk += "\n\n" + paragraph
        
        if current_chunk:
            chunks.append({
                "text": current_chunk.strip(),
                "length": len(current_chunk),
                "metadata": {"type": "paragraph", "index": len(chunks)}
            })
        
        return chunks

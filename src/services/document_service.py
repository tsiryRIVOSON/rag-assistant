# src/services/document_service.py
import asyncio
from pathlib import Path
from typing import List, Dict
import uuid
from datetime import datetime
import logging

from ..core.document_processor import DocumentProcessor
from ..core.chunking import IntelligentChunker
from ..core.embeddings import EmbeddingGenerator
from ..retrieval.vector_store import VectorStore

logger = logging.getLogger(__name__)

class DocumentService:
    """Service de gestion des documents optimisé"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.processor = DocumentProcessor()
        self.chunker = IntelligentChunker(max_chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.embedder = EmbeddingGenerator()
        self.vector_store = VectorStore()
        self.documents_cache = {}
    
    async def process_document(self, filepath: Path) -> Dict:
        """Traite un document pour l'indexation"""
        try:
            logger.info(f"Début traitement: {filepath}")
            
            # 1. Extraction
            text = await asyncio.to_thread(self.processor.extract_from_path, filepath)
            
            # 2. Chunking optimisé
            chunks = await asyncio.to_thread(
                self.chunker.chunk_text, 
                text, 
                method="semantic"  # Utiliser le découpage sémantique
            )
            
            # 3. Embeddings (avec cache)
            texts = [chunk["text"] for chunk in chunks]
            embeddings = await asyncio.to_thread(self.embedder.generate, texts)
            
            # 4. Métadonnées détaillées
            doc_id = str(uuid.uuid4())
            metadata = []
            for i, chunk in enumerate(chunks):
                metadata.append({
                    "doc_id": doc_id,
                    "name": filepath.name,
                    "filename": filepath.name,
                    "page": chunk.get("metadata", {}).get("start", 0) // 1000 + 1,  # Estimation
                    "chunk_index": i,
                    "chunk_type": chunk.get("metadata", {}).get("type", "unknown"),
                    "timestamp": datetime.now().isoformat()
                })
            
            # 5. Stockage
            await asyncio.to_thread(
                self.vector_store.add,
                embeddings,
                texts,
                metadata
            )
            
            logger.info(f"Document traité: {doc_id} ({len(chunks)} chunks)")
            return {
                "id": doc_id,
                "filename": filepath.name,
                "chunks_count": len(chunks),
                "processed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Erreur traitement {filepath}: {e}")
            raise
    
    async def search_documents(self, query: str, top_k: int = 5) -> List[Dict]:
        """Recherche par similarité"""
        query_embedding = await asyncio.to_thread(self.embedder.generate_single, query)
        return await asyncio.to_thread(self.vector_store.search, query_embedding, top_k)

    async def list_documents(self) -> List[Dict]:
        docs = self.vector_store.list_documents()
        return [
            {
                "id": d["id"],
                "name": d["name"],
                "status": "indexed",
                "chunks_count": d.get("chunks", 1),
            }
            for d in docs
        ]

    async def get_document(self, document_id: str) -> Dict:
        for d in await self.list_documents():
            if d["id"] == document_id:
                return d
        from ..exceptions.custom_exceptions import DocumentProcessingError
        raise DocumentProcessingError("Document introuvable", document_name=document_id)

    async def delete_document(self, document_id: str) -> bool:
        docs = self.vector_store.list_documents()
        for d in docs:
            if d["id"] == document_id:
                return self.vector_store.delete_document(d["name"])
        return False


# src/api/routes.py
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from pathlib import Path

from ..services.rag_service import RAGService
from ..services.document_service import DocumentService
from ..services.evaluation_service import EvaluationService
from ..exceptions.custom_exceptions import *

app = FastAPI(title="RAG Assistant API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modèles Pydantic
class QueryRequest(BaseModel):
    query: str
    # [OK] Changé de "llama3" à "phi3" pour être cohérent avec l'UI
    model: Optional[str] = "phi3" 
    temperature: Optional[float] = 0.7
    top_k: Optional[int] = 5

class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    metrics: dict
    latency: float

class DocumentResponse(BaseModel):
    id: str
    name: str
    status: str
    chunks_count: int

class EvaluationResponse(BaseModel):
    faithfulness: float
    relevance: float
    hallucination_rate: float
    accuracy: float

# Services
rag_service = RAGService()
doc_service = DocumentService()
eval_service = EvaluationService()

@app.get("/")
async def root():
    return {"message": "RAG Assistant API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Interroger le RAG avec une question"""
    try:
        result = await rag_service.process_query(
            query=request.query,
            model=request.model,
            temperature=request.temperature,
            top_k=request.top_k
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Uploader un document pour indexation"""
    try:
        # Sauvegarder le fichier
        file_path = Path("data/documents/input") / file.filename
        os.makedirs(file_path.parent, exist_ok=True)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Traiter le document
        result = await doc_service.process_document(file_path)
        
        return {"status": "success", "document": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/documents", response_model=List[DocumentResponse])
async def list_documents():
    """Lister les documents indexés"""
    try:
        documents = await doc_service.list_documents()
        return documents
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{document_id}")
async def get_document(document_id: str):
    """Récupérer les détails d'un document"""
    try:
        document = await doc_service.get_document(document_id)
        return document
    except DocumentProcessingError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Supprimer un document"""
    try:
        await doc_service.delete_document(document_id)
        return {"status": "success", "message": f"Document {document_id} supprimé"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_rag():
    """Évaluer les performances du RAG"""
    try:
        evaluation = await eval_service.run_evaluation()
        return evaluation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models")
async def list_models():
    """Lister les modèles LLM disponibles"""
    try:
        models = await rag_service.list_models()
        return {"models": models}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/models/change")
async def change_model(model_name: str):
    """Changer le modèle LLM"""
    try:
        await rag_service.change_model(model_name)
        return {"status": "success", "model": model_name}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/metrics")
async def get_metrics():
    """Récupérer les métriques de performance"""
    try:
        metrics = await rag_service.get_metrics()
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket pour chat en temps réel
from fastapi import WebSocket, WebSocketDisconnect

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Traiter la requête
            result = await rag_service.process_query(data)
            await websocket.send_json(result)
    except WebSocketDisconnect:
        logger.info("WebSocket déconnecté")
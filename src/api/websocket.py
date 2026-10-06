# src/api/websocket.py
import asyncio
from typing import List, Dict
from fastapi import WebSocket, WebSocketDisconnect
import json
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    """Gestionnaire de connexions WebSocket"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_metadata: Dict[WebSocket, dict] = {}
    
    async def connect(self, websocket: WebSocket):
        """Accepte une connexion WebSocket"""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_metadata[websocket] = {
            "connected_at": asyncio.get_event_loop().time(),
            "message_count": 0
        }
        logger.info(f"Client connecté. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Déconnecte un client"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        logger.info(f"Client déconnecté. Total: {len(self.active_connections)}")
    
    async def send_message(self, websocket: WebSocket, message: dict):
        """Envoie un message à un client spécifique"""
        try:
            await websocket.send_json(message)
            self.connection_metadata[websocket]["message_count"] += 1
        except Exception as e:
            logger.error(f"Erreur envoi message: {e}")
    
    async def broadcast(self, message: dict):
        """Diffuse un message à tous les clients"""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Erreur broadcast: {e}")
    
    async def send_typing(self, websocket: WebSocket):
        """Envoie un indicateur de frappe"""
        await self.send_message(websocket, {"type": "typing"})
    
    async def send_error(self, websocket: WebSocket, error: str):
        """Envoie une erreur"""
        await self.send_message(websocket, {"type": "error", "error": error})
    
    def get_stats(self) -> dict:
        """Récupère les statistiques des connexions"""
        return {
            "active_connections": len(self.active_connections),
            "total_messages": sum(
                meta["message_count"] 
                for meta in self.connection_metadata.values()
            )
        }

# Instance globale du gestionnaire
manager = ConnectionManager()

async def handle_websocket(websocket: WebSocket, rag_service):
    """Gère une connexion WebSocket"""
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_json()
            
            # Traiter la requête
            if data["type"] == "query":
                await manager.send_typing(websocket)
                
                # Traiter la requête RAG
                result = await rag_service.process_query(
                    query=data["query"],
                    model=data.get("model", "llama3")
                )
                
                # Envoyer la réponse
                await manager.send_message(websocket, {
                    "type": "response",
                    "data": result
                })
            
            elif data["type"] == "ping":
                await manager.send_message(websocket, {"type": "pong"})
            
            elif data["type"] == "evaluate":
                # Évaluation en temps réel
                evaluation = await rag_service.evaluate_response(
                    data["query"],
                    data["response"]
                )
                await manager.send_message(websocket, {
                    "type": "evaluation",
                    "data": evaluation
                })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"Erreur WebSocket: {e}")
        manager.disconnect(websocket)
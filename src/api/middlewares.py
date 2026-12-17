# src/api/middlewares.py
from fastapi import Request
from fastapi.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
import time
import logging
from typing import Callable

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware pour log les requêtes"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        
        # Log requête
        logger.info(f"Requête: {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        # Log réponse
        process_time = time.time() - start_time
        logger.info(f"Réponse: {response.status_code} - {process_time:.2f}s")
        
        response.headers["X-Process-Time"] = str(process_time)
        return response

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware pour limiter le taux de requêtes"""
    
    def __init__(self, app, calls_per_minute: int = 60):
        super().__init__(app)
        self.calls_per_minute = calls_per_minute
        self.call_counts = {}
    
    async def dispatch(self, request: Request, call_next: Callable):
        client_ip = request.client.host
        
        # Compter les appels
        if client_ip not in self.call_counts:
            self.call_counts[client_ip] = []
        
        import time
        current_time = time.time()
        # Nettoyer les appels anciens
        self.call_counts[client_ip] = [
            t for t in self.call_counts[client_ip] 
            if current_time - t < 60
        ]
        
        if len(self.call_counts[client_ip]) >= self.calls_per_minute:
            import json
            return JSONResponse(
                status_code=429,
                content={"error": "Trop de requêtes, veuillez attendre"}
            )
        
        self.call_counts[client_ip].append(current_time)
        return await call_next(request)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware pour ajouter des headers de sécurité"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)
        
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response
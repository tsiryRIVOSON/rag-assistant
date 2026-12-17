# src/utils/decorators.py
import time
import functools
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

def timer(func: Callable) -> Callable:
    """Décorateur pour mesurer le temps d'exécution"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        logger.info(f"{func.__name__} exécuté en {elapsed:.2f}s")
        return result
    return wrapper

def retry(max_attempts: int = 3, delay: float = 1.0) -> Callable:
    """Décorateur pour réessayer en cas d'échec"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts - 1:
                        raise
                    logger.warning(f"Tentative {attempt + 1}/{max_attempts} échouée: {e}")
                    time.sleep(delay)
            return None
        return wrapper
    return decorator

def cache_result(func: Callable) -> Callable:
    """Décorateur pour mettre en cache le résultat"""
    cache = {}
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        # Créer une clé de cache
        key = str(args) + str(kwargs)
        if key in cache:
            logger.debug(f"Cache hit pour {func.__name__}")
            return cache[key]
        
        result = func(*args, **kwargs)
        cache[key] = result
        return result
    return wrapper

def log_execution(func: Callable) -> Callable:
    """Décorateur pour logger l'exécution"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        logger.info(f"Début {func.__name__}")
        result = func(*args, **kwargs)
        logger.info(f"Fin {func.__name__}")
        return result
    return wrapper

def require_context(func: Callable) -> Callable:
    """Décorateur pour vérifier le contexte"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        # Vérifier si le premier argument est un contexte valide
        if args and hasattr(args[0], 'context'):
            if args[0].context is None:
                raise ValueError("Contexte requis pour cette opération")
        return func(*args, **kwargs)
    return wrapper
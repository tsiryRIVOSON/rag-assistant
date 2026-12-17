# src/exceptions/error_handlers.py
import logging
import traceback
from functools import wraps
from typing import Callable, Any
import sys

logger = logging.getLogger(__name__)

def error_handler(func: Callable) -> Callable:
    """Décorateur pour gérer les erreurs"""
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Erreur dans {func.__name__}: {e}")
            logger.error(traceback.format_exc())
            raise
    return wrapper

def safe_execute(default: Any = None) -> Callable:
    """Décorateur pour exécuter une fonction sans erreur"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.warning(f"Erreur dans {func.__name__}: {e}")
                return default
        return wrapper
    return decorator

class ErrorHandler:
    """Gestionnaire global d'erreurs"""
    
    @staticmethod
    def handle_exception(exc_type, exc_value, exc_traceback):
        """Gestionnaire global d'exceptions"""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        logger.error("Unhandled exception", exc_info=(exc_type, exc_value, exc_traceback))
    
    @staticmethod
    def setup_global_handler():
        """Configure le gestionnaire global"""
        sys.excepthook = ErrorHandler.handle_exception
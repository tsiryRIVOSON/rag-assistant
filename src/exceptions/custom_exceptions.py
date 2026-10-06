# src/exceptions/custom_exceptions.py
class RAGException(Exception):
    """Exception de base pour le RAG"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class DocumentProcessingError(RAGException):
    """Erreur lors du traitement des documents"""
    def __init__(self, message: str, document_name: str = None):
        if document_name:
            message = f"Erreur sur {document_name}: {message}"
        super().__init__(message, status_code=400)

class EmbeddingGenerationError(RAGException):
    """Erreur lors de la génération d'embeddings"""
    def __init__(self, message: str = "Impossible de générer les embeddings"):
        super().__init__(message, status_code=500)

class RetrievalError(RAGException):
    """Erreur lors de la recherche"""
    def __init__(self, message: str = "Erreur lors de la recherche"):
        super().__init__(message, status_code=404)

class LLMError(RAGException):
    """Erreur lors de l'appel au LLM"""
    def __init__(self, message: str, model: str = None):
        if model:
            message = f"Erreur avec {model}: {message}"
        super().__init__(message, status_code=503)

class GuardrailViolation(RAGException):
    """Violation des gardrails de sécurité"""
    def __init__(self, message: str = "Contenu sensible ou injection détectée"):
        super().__init__(message, status_code=403)

class EvaluationError(RAGException):
    """Erreur lors de l'évaluation"""
    def __init__(self, message: str = "Erreur d'évaluation"):
        super().__init__(message, status_code=500)

class ConfigurationError(RAGException):
    """Erreur de configuration"""
    def __init__(self, message: str = "Erreur de configuration"):
        super().__init__(message, status_code=500)
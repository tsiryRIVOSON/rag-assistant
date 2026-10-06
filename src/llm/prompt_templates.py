# src/llm/prompt_templates.py
class PromptTemplates:
    """Templates de prompts optimisés"""
    
    @staticmethod
    def get_template(template_type: str) -> dict:
        """Retourne un template de prompt"""
        
        templates = {
            "rag": {
                "system": """You are an AI assistant for corporate document analysis. 
                Answer questions based ONLY on the provided context. 
                If you don't know, say 'I don't know'.
                Be precise, concise, and professional.
                Cite specific sections when relevant.
                
                Rules:
                1. Use only information from context
                2. Never invent or add information
                3. If uncertain, say so clearly
                4. Maintain professional tone""",
                "user": "Context: {context}\n\nQuestion: {question}"
            },
            
            "evaluation": {
                "system": """Evaluate the accuracy of responses based on:
                1. Faithfulness to source text
                2. Relevance to question
                3. Completeness
                4. Absence of hallucinations""",
                "user": "Question: {question}\nResponse: {response}\nContext: {context}\n\nEvaluation:"
            }
        }
        
        return templates.get(template_type, templates["rag"])
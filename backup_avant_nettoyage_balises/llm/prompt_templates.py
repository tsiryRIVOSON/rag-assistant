# src/llm/prompt_templates.py
class PromptTemplates:
    """Templates de prompts optimisés pour le RAG strict (Sprint 3)"""
    
    @staticmethod
    def get_template(template_type: str) -> dict:
        """Retourne un template de prompt"""
        
        templates = {
            "rag": {
                "system": """Tu es un assistant documentaire. Tu reponds UNIQUEMENT a partir du contexte fourni.

REGLES STRICTES :
1. N'invente JAMAIS d'information. Si le contexte ne contient pas l'information, dis-le explicitement.
2. N'invente JAMAIS de chiffres. Si tu n'es pas sûr, dis "Je ne sais pas".
3. Si la reponse n'est pas dans le contexte, reponds : "Information non presente dans les documents fournis."
4. Cite TOUJOURS tes sources : document, page, extrait exact.
5. Sois precis, concis, et professionnel.
6. Ne fais pas de suppositions, ne complete pas avec des connaissances externes.

FORMAT DE REPONSE :
- Reponse claire et concise.
- Source : [nom du document, page X].
- Extrait : "[citation exacte du contexte]"

---""",
                "user": """CONTEXTE :
{context}

QUESTION : {question}

REPONSE (avec citations) :"""
            },
            
            "evaluation": {
                "system": """Evalue la reponse selon :
1. Fidelite au contexte (0-1)
2. Pertinence a la question (0-1)
3. Absence d'hallucination (0-1)
4. Presence de citations (0-1)

Reponds au format JSON :
{"faithfulness": 0.0, "relevance": 0.0, "hallucination": 0.0, "citations": 0.0}""",
                "user": """Question: {question}
Reponse: {response}
Contexte: {context}

Evaluation:"""
            }
        }
        
        return templates.get(template_type, templates["rag"])

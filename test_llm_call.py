#!/usr/bin/env python3
"""
Test direct de l'appel au LLM.
"""

from app.core.llm_client import call_llm

def test_llm_call():
    """Teste l'appel direct au LLM."""
    try:
        print("Test de l'appel au LLM DeepSeek via OpenRouter...")
        
        # Test avec une question simple
        question = "Quels sont les symptômes d'un infarctus du myocarde ?"
        print(f"Question: {question}")
        
        response = call_llm(question)
        print(f"Réponse: {response}")
        
    except Exception as e:
        print(f"Erreur lors de l'appel au LLM: {e}")
        
        # Essayer avec une URL complète
        import requests
        from app.core.config import settings
        
        print("\nTest avec une configuration manuelle...")
        
        headers = {
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "Test RAG"
        }
        
        payload = {
            "model": settings.MODEL_NAME,
            "messages": [
                {"role": "user", "content": question}
            ],
        }
        
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json=payload,
                headers=headers,
                timeout=30
            )
            print(f"Code de statut: {response.status_code}")
            print(f"Réponse: {response.text}")
        except Exception as e2:
            print(f"Erreur avec configuration manuelle: {e2}")

if __name__ == "__main__":
    test_llm_call()
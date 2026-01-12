import requests
from langchain_openai import OpenAIEmbeddings # type: ignore
from app.core.config import settings

# Configuration des embeddings pour OpenRouter/DeepSeek
_embeddings_model = OpenAIEmbeddings(
    model="text-embedding-3-small",  # Modèle d'embeddings compatible
    openai_api_key=settings.OPENROUTER_API_KEY,
    openai_api_base=settings.OPENROUTER_URL
)

def call_llm(prompt: str) -> str:
    """Appelle le LLM DeepSeek via OpenRouter avec le prompt fourni."""
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",  # Obligatoire pour OpenRouter
        "X-Title": "Clinical RAG System"  # Nom plus descriptif
    }

    payload = {
        "model": settings.MODEL_NAME,  # deepseek/deepseek-chat-v3.1
        "messages": [
            {
                "role": "system", 
                "content": (
                    "Tu es un système de RAG clinique. "
                    "Réponds aux questions médicales en t'appuyant uniquement "
                    "sur le contexte clinique fourni. "
                    "Si la réponse n'est pas dans le contexte, dis que tu ne sais pas. "
                    "Réponds toujours en français."
                )
            },
            {"role": "user", "content": prompt}
        ],
    }

    try:
        response = requests.post(
            f"{settings.OPENROUTER_URL}/chat/completions", 
            json=payload, 
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        raise Exception(f"Erreur LLM: {str(e)}")

def call_llm_patient(prompt: str) -> str:
    """Appelle le LLM pour simuler un patient virtuel."""
    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost",
        "X-Title": "Patient Virtual Simulation"
    }

    payload = {
        "model": settings.MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": prompt  # Le prompt contient déjà toutes les instructions
            }
        ],
    }

    try:
        response = requests.post(
            f"{settings.OPENROUTER_URL}/chat/completions",
            json=payload,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        raise Exception(f"Erreur LLM Patient: {str(e)}")

def get_embeddings_model():
    """Retourne le modèle d'embeddings déjà initialisé."""
    return _embeddings_model


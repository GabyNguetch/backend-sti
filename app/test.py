# sauvegarde ce fichier par ex: openrouter_openai_client.py
import os
from openai import OpenAI
import sys

# Récupère la clé depuis une variable d'environnement
API_KEY = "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"
if not API_KEY:
    print("Erreur: définis la variable d'environnement OPENROUTER_API_KEY avec ta clé.")
    print("Exemple (bash): export OPENROUTER_API_KEY='sk-...'")
    sys.exit(1)

# Optionnel: renseigner le referer / titre pour le ranking d'openrouter (ou laisser None)
HTTP_REFERER = os.getenv("OPENROUTER_REFERER")  # ex: "https://monsite.example"
X_TITLE = os.getenv("OPENROUTER_X_TITLE")      # ex: "MonSite"

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",  # router vers OpenRouter
    api_key=API_KEY,
)

try:
    extra_headers = {}
    if HTTP_REFERER:
        extra_headers["HTTP-Referer"] = HTTP_REFERER
    if X_TITLE:
        extra_headers["X-Title"] = X_TITLE

    resp = client.chat.completions.create(
        model="deepseek/deepseek-chat-v3.1:free",  # ou "openai/gpt-4o" si disponible via ton endpoint
        messages=[
            {"role": "user", "content": "What is the meaning of life?"}
        ],
        extra_headers=extra_headers or None,  # None = pas d'en-têtes optionnels
        # max_tokens=512, temperature=0.7  # tu peux décommenter pour ajuster
    )

    # Affichage simple de la réponse
    choice = resp.choices[0]
    # selon la version du client, le message peut être dans choice.message.content
    content = None
    if hasattr(choice, "message") and getattr(choice.message, "content", None):
        content = choice.message.content
    elif getattr(choice, "text", None):
        content = choice.text
    else:
        # fallback: imprimer l'objet entier
        print("Réponse (raw):", resp)
    if content:
        print("=== Réponse du modèle ===")
        print(content)
        print("=========================")

except Exception as e:
    print("Erreur lors de l'appel à l'API :", str(e))
    # Optionnel: afficher plus de détails si nécessaire

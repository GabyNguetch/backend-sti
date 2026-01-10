import os
from dotenv import load_dotenv

# Charge les variables depuis le fichier .env
load_dotenv(".env")  # Ajuste le chemin si nécessaire

class Settings:
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_URL = os.getenv("OPENROUTER_URL", "https://openrouter.ai/api/v1")  # Valeur par défaut
    MODEL_NAME = os.getenv("MODEL_NAME", "deepseek/deepseek-chat-v3.1")      # Valeur par défaut
    DATABASE_URL = os.getenv("DATABASE_URL")

# Instancie les settings
settings = Settings()

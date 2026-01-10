#!/usr/bin/env python3
"""
Test de la connexion à la base de données depuis l'API.
"""

import os
from app.core.config import settings
from app.database.connection import engine, SessionLocal

def test_api_connection():
    """Teste la connexion à la base de données depuis l'API."""
    try:
        print(f"Configuration actuelle:")
        print(f"DATABASE_URL: {settings.DATABASE_URL}")
        print(f"OPENROUTER_API_KEY: {bool(settings.OPENROUTER_API_KEY)}")
        
        # Tester la connexion
        with SessionLocal() as db:
            from sqlalchemy import text
            result = db.execute(text("SELECT COUNT(*) FROM cas_cliniques"))
            count = result.scalar()
            print(f"\nConnexion réussie depuis l'API!")
            print(f"Nombre de cas cliniques: {count}")
            
            if count > 0:
                # Afficher un exemple
                result = db.execute(text("SELECT id, titre FROM cas_cliniques LIMIT 1"))
                example = result.fetchone()
                print(f"Exemple: Cas {example[0]} - {example[1]}")
            else:
                print("Aucun cas clinique trouvé dans la base de données.")
                
    except Exception as e:
        print(f"Erreur de connexion depuis l'API: {e}")
        
        # Essayer avec une connexion directe
        try:
            import psycopg2
            conn = psycopg2.connect(
                dbname='postgres',
                user='postgres',
                password='charielle1',
                host='localhost',
                port='5433'
            )
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cas_cliniques")
            count = cursor.fetchone()[0]
            print(f"\nConnexion directe réussie!")
            print(f"Nombre de cas cliniques: {count}")
            conn.close()
        except Exception as e2:
            print(f"Erreur de connexion directe: {e2}")

if __name__ == "__main__":
    test_api_connection()
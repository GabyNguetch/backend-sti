#!/usr/bin/env python3
"""
Script d'initialisation de la base de données avec pgvector pour le RAG clinique.
Ce script doit être exécuté après le démarrage du conteneur TimescaleDB.
"""

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from app.core.config import settings

def init_database():
    """Initialise la base de données avec l'extension pgvector."""
    try:
        # Connexion à la base de données
        conn = psycopg2.connect(
            dbname=os.getenv("POSTGRES_DB", "postgres"),
            user=os.getenv("POSTGRES_USER", "postgres"),
            password=os.getenv("POSTGRES_PASSWORD", "charielle1"),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5433")
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        
        cursor = conn.cursor()
        
        # Vérification et création de l'extension pgvector
        cursor.execute("SELECT 1 FROM pg_extension WHERE extname = 'vector'")
        if not cursor.fetchone():
            print("Installation de l'extension pgvector...")
            cursor.execute("CREATE EXTENSION vector")
            print("Extension pgvector installée avec succès.")
        else:
            print("Extension pgvector déjà installée.")
        
        # Création de la table si elle n'existe pas
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS cas_cliniques (
            id SERIAL PRIMARY KEY,
            titre TEXT,
            contexte TEXT,
            symptomes TEXT,
            diagnostic TEXT,
            examens TEXT,
            traitement TEXT,
            suivi TEXT,
            content TEXT,
            embedding vector(1536)  -- Dimension typique pour les embeddings
        )
        """)
        
        print("Table cas_cliniques créée ou déjà existante.")
        
        # Vérifier et ajouter les colonnes manquantes si la table existe déjà
        cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = 'cas_cliniques'
        """)
        
        columns = cursor.fetchall()
        existing_columns = {col[0]: col[1] for col in columns}
        
        if 'content' not in existing_columns:
            print("Ajout de la colonne 'content'...")
            cursor.execute("ALTER TABLE cas_cliniques ADD COLUMN content TEXT")
        
        if 'embedding' not in existing_columns:
            print("Ajout de la colonne 'embedding'...")
            cursor.execute("ALTER TABLE cas_cliniques ADD COLUMN embedding vector(1536)")
        elif existing_columns.get('embedding') != 'vector':
            print("Conversion de la colonne 'embedding' en type vector...")
            # Si la colonne existe mais n'est pas de type vector, essayer de la convertir
            cursor.execute("ALTER TABLE cas_cliniques ALTER COLUMN embedding TYPE vector(1536) USING embedding::vector(1536)")
        
        cursor.close()
        conn.close()
        print("Initialisation de la base de données terminée avec succès.")
        
    except Exception as e:
        print(f"Erreur lors de l'initialisation de la base de données: {e}")
        raise

if __name__ == "__main__":
    init_database()
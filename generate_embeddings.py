#!/usr/bin/env python3
"""
Script pour générer les embeddings pour les cas cliniques existants.
"""

import os
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from app.core.llm_client import get_embeddings_model

def generate_embeddings():
    """Génère les embeddings pour tous les cas cliniques qui n'en ont pas."""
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
        
        print("=== Génération des embeddings ===")
        
        # Récupérer les cas sans embeddings
        cursor.execute("""
        SELECT id, 
               COALESCE(titre, '') || ' ' || 
               COALESCE(contexte, '') || ' ' || 
               COALESCE(symptomes, '') || ' ' ||
               COALESCE(diagnostic, '') || ' ' ||
               COALESCE(examens, '') || ' ' ||
               COALESCE(traitement, '') || ' ' ||
               COALESCE(suivi, '') as full_content
        FROM cas_cliniques
        WHERE embedding IS NULL AND 
              (titre IS NOT NULL OR contexte IS NOT NULL OR symptomes IS NOT NULL)
        LIMIT 50  -- Limite pour éviter de surcharger le système
        """)
        
        cases_to_process = cursor.fetchall()
        print(f"Nombre de cas à traiter: {len(cases_to_process)}")
        
        if not cases_to_process:
            print("Aucun cas à traiter ou tous les cas ont déjà des embeddings.")
            return
        
        # Obtenir le modèle d'embeddings
        embeddings_model = get_embeddings_model()
        
        # Traiter chaque cas
        for case_id, content in cases_to_process:
            try:
                print(f"Traitement du cas {case_id}...")
                
                # Générer l'embedding
                embedding = embeddings_model.embed_query(content)
                
                # Mettre à jour la base de données
                # Convertir l'embedding en tableau pour pgvector
                cursor.execute("""
                UPDATE cas_cliniques
                SET embedding = %s::vector, 
                    content = %s
                WHERE id = %s
                """, (embedding, content, case_id))
                
                print(f"Cas {case_id} mis à jour avec succès.")
                
            except Exception as e:
                print(f"Erreur lors du traitement du cas {case_id}: {e}")
                continue
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"\nGénération des embeddings terminée. {len(cases_to_process)} cas traités.")
        
    except Exception as e:
        print(f"Erreur lors de la génération des embeddings: {e}")
        raise

if __name__ == "__main__":
    generate_embeddings()
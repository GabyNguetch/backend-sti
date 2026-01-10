from sqlalchemy.orm import Session
from app.database.models import ClinicalCase
from sqlalchemy import text

def search_similar_cases(db: Session, embedding: list, limit: int = 3):
    """
    Recherche des cas cliniques similaires en utilisant les embeddings.
    
    Args:
        db: Session de base de données
        embedding: Vecteur d'embedding de la requête
        limit: Nombre maximum de résultats à retourner
        
    Returns:
        Liste des cas similaires avec leur distance
    """
    try:
        # Requête pour trouver les cas similaires en utilisant l'opérateur <=> de pgvector
        query = text("""
            SELECT id, 
                   COALESCE(content, '') as content,
                   embedding <=> CAST(:embedding AS vector) AS distance
            FROM cas_cliniques
            WHERE embedding IS NOT NULL
            ORDER BY distance
            LIMIT :limit
        """)

        result = db.execute(query, {"embedding": embedding, "limit": limit})
        return [row for row in result]
    except Exception as e:
        # En cas d'erreur, essayer une requête plus simple
        print(f"Erreur dans la recherche de similarité: {e}")
        
        # Requête de secours pour vérifier si la table existe
        try:
            simple_query = text("SELECT id FROM cas_cliniques LIMIT 1")
            db.execute(simple_query)
            print("La table cas_cliniques existe mais il y a un problème avec les colonnes.")
        except Exception as e2:
            print(f"Erreur de base de données: {e2}")
        
        return []
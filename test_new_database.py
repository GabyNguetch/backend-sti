#!/usr/bin/env python3
"""
Test de la connexion à la nouvelle base de données Render.
"""

from app.database.connection import SessionLocal, engine
from sqlalchemy import text
from app.database.models import ClinicalCaseEnriched

def test_new_database():
    """Teste la connexion à la nouvelle base de données."""
    try:
        print("=== Test de la nouvelle base de données Render ===")
        
        # 1. Tester la connexion
        with SessionLocal() as db:
            try:
                # Test simple de connexion
                db.execute(text("SELECT 1"))
                print("✅ Connexion à la base de données réussie !")
                
                # 2. Vérifier les tables disponibles
                tables_query = text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                    ORDER BY table_name
                """)
                tables = db.execute(tables_query).fetchall()
                
                print(f"\n📋 Tables disponibles ({len(tables)}):")
                for table in tables:
                    print(f"   - {table[0]}")
                
                # 3. Vérifier si la table cas_cliniques_enrichis existe
                enriched_cases_query = text("""
                    SELECT COUNT(*) 
                    FROM cas_cliniques_enrichis
                """)
                try:
                    count = db.execute(enriched_cases_query).scalar()
                    print(f"\n✅ Table cas_cliniques_enrichis trouvée avec {count} cas")
                    
                    if count > 0:
                        # Afficher un exemple
                        example_query = text("""
                            SELECT id, titre, diagnostic
                            FROM cas_cliniques_enrichis
                            LIMIT 3
                        """)
                        examples = db.execute(example_query).fetchall()
                        
                        print(f"\n📝 Exemples de cas:")
                        for case in examples:
                            print(f"   ID {case.id}: {case.titre} → {case.diagnostic}")
                        
                        print(f"\n🎉 Vous pouvez utiliser ces IDs pour tester le système !")
                        print(f"Exemple: python test_specific_case.py 1")
                    else:
                        print("⚠️  La table existe mais est vide")
                        
                except Exception as e:
                    print(f"❌ Table cas_cliniques_enrichis non trouvée: {e}")
                    
                    # Vérifier si l'ancienne table existe
                    try:
                        old_count = db.execute(text("SELECT COUNT(*) FROM cas_cliniques")).scalar()
                        print(f"⚠️  Ancienne table cas_cliniques trouvée avec {old_count} cas")
                        print("   Vous devrez migrer les données vers le nouveau format")
                    except:
                        print("❌ Aucune table de cas cliniques trouvée")
                        
            except Exception as e:
                print(f"❌ Erreur de connexion: {e}")
                return
                
    except Exception as e:
        print(f"❌ Erreur générale: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_database()
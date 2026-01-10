#!/usr/bin/env python3
"""
Test du contexte généré pour le patient virtuel (sans appel LLM).
"""

from app.services.clinical_rag import build_patient_context
from app.database.connection import SessionLocal
from sqlalchemy import text

def test_patient_context():
    """Teste la génération de contexte pour le patient virtuel."""
    try:
        print("=== Test de génération de contexte patient ===")
        
        # 1. Charger un cas clinique depuis la base de données
        with SessionLocal() as db:
            case_query = text("""
                SELECT id, titre, contexte, symptomes, diagnostic, examens, traitement, suivi, content
                FROM cas_cliniques
                WHERE id = 1
                LIMIT 1
            """)
            clinical_case = db.execute(case_query).fetchone()
            
            if not clinical_case:
                print("Aucun cas clinique trouvé avec l'ID 1")
                return
                
            print(f"Cas clinique chargé: {clinical_case.titre}")
            print(f"Diagnostic: {clinical_case.diagnostic}")
            print(f"Contexte: {clinical_case.contexte[:100]}...")
            print(f"Symptômes: {clinical_case.symptomes[:100]}...")
            print("\n" + "="*60)
            
        # 2. Question de test
        question = "Bonjour, comment vous sentez-vous aujourd'hui ?"
        
        # 3. Générer le contexte du patient
        patient_context = build_patient_context(clinical_case, question)
        
        print(f"Question: {question}")
        print("\nContexte généré pour le LLM:")
        print("="*60)
        print(patient_context)
        print("="*60)
        print(f"\nLongueur du contexte: {len(patient_context)} caractères")
        
        # 4. Afficher les informations extraites
        from app.services.clinical_rag import extract_age_from_context, extract_gender_from_context, extract_medical_history
        
        print(f"\nInformations extraites:")
        print(f"- Âge: {extract_age_from_context(clinical_case.contexte)}")
        print(f"- Genre: {extract_gender_from_context(clinical_case.contexte)}")
        print(f"- Antécédents: {extract_medical_history(clinical_case.contexte)}")
        
        print("\n=== Test terminé ===")
        
    except Exception as e:
        print(f"Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_patient_context()
#!/usr/bin/env python3
"""
Test direct du système de patient virtuel sans API.
"""

from app.services.clinical_rag import build_patient_context
from app.core.llm_client import call_llm_patient
from app.database.connection import SessionLocal
from sqlalchemy import text

def test_patient_direct():
    """Teste directement le système de patient virtuel."""
    try:
        print("=== Test direct du système de patient virtuel ===")
        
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
            print("\n" + "="*50)
            
        # 2. Questions de test
        questions = [
            "Bonjour, comment vous sentez-vous aujourd'hui ?",
            "Depuis quand avez-vous ces symptômes ?",
            "Pouvez-vous décrire votre douleur ?",
            "Avez-vous des antécédents médicaux ?",
            "Qu'est-ce qui aggrave vos symptômes ?"
        ]
        
        # 3. Tester chaque question
        for i, question in enumerate(questions, 1):
            print(f"\nQuestion {i}: {question}")
            
            # Construire le contexte du patient
            patient_context = build_patient_context(clinical_case, question)
            
            # Appeler le LLM pour obtenir la réponse du patient
            try:
                patient_response = call_llm_patient(patient_context)
                print(f"Réponse du patient: {patient_response}")
                print("-" * 60)
            except Exception as e:
                print(f"Erreur LLM: {e}")
                
        print("\n=== Test terminé ===")
        
    except Exception as e:
        print(f"Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_patient_direct()
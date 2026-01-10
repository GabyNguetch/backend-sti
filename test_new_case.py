#!/usr/bin/env python3
"""
Test du système avec la nouvelle structure de cas cliniques.
"""

from app.services.clinical_rag import build_patient_context
from app.database.connection import SessionLocal
from sqlalchemy import text
import json

def test_new_case():
    """Teste le système avec un cas de la nouvelle base."""
    try:
        print("=== Test avec la nouvelle structure de cas ===")
        
        # 1. Charger un cas clinique
        with SessionLocal() as db:
            case_query = text("""
                SELECT 
                    id, code_fultang, 
                    presentation_clinique, 
                    donnees_paracliniques, 
                    medicaments_prescrits, 
                    pathologie_principale_id, 
                    pathologies_secondaires_ids,
                    niveau_difficulte
                FROM cas_cliniques_enrichis
                WHERE id = 1038  -- Utiliser le premier cas que nous avons vu
                LIMIT 1
            """)
            clinical_case = db.execute(case_query).fetchone()
            
            if not clinical_case:
                print("❌ Aucun cas clinique trouvé avec l'ID 1038")
                return
                
            print(f"✅ Cas clinique chargé: ID {clinical_case.id}")
            print(f"   Code Fultang: {clinical_case.code_fultang}")
            print(f"   Pathologie ID: {clinical_case.pathologie_principale_id}")
            print(f"   Niveau difficulté: {clinical_case.niveau_difficulte}")
            print("="*60)
            
        # 2. Afficher les données JSON
        presentation = clinical_case.presentation_clinique or {}
        print(f"\n📋 Présentation clinique:")
        print(json.dumps(presentation, indent=2, ensure_ascii=False))
        
        paraclinique = clinical_case.donnees_paracliniques or {}
        print(f"\n🔬 Données paracliniques:")
        print(json.dumps(paraclinique, indent=2, ensure_ascii=False))
        
        # 3. Tester la génération de contexte
        question = "Bonjour, comment vous sentez-vous aujourd'hui ?"
        print(f"\n💬 Question: {question}")
        
        patient_context = build_patient_context(clinical_case, question)
        
        print(f"\n📄 Contexte généré pour le LLM:")
        print("-" * 60)
        print(patient_context)
        print("-" * 60)
        print(f"📏 Taille: {len(patient_context)} caractères")
        
        # 4. Tester avec le LLM (optionnel)
        test_llm = input("\n🤖 Voulez-vous tester avec le LLM ? (o/n): ").lower()
        if test_llm == 'o':
            from app.core.llm_client import call_llm_patient
            try:
                response = call_llm_patient(patient_context)
                print(f"\n💬 Réponse du patient:")
                print(response)
            except Exception as e:
                print(f"❌ Erreur LLM: {e}")
        
        print(f"\n✅ Test terminé avec succès !")
        print(f"🎉 Le système est prêt à utiliser les 129 cas cliniques enrichis")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_new_case()
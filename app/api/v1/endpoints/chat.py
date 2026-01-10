from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.request import ChatRequest
from app.database.connection import SessionLocal
from app.database.crud import search_similar_cases
from app.services.clinical_rag import build_patient_context
from app.core.llm_client import call_llm_patient, get_embeddings_model

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{case_id}")
async def chat(req: ChatRequest, case_id: int, db: Session = Depends(get_db)):
    try:
        # 1. Charger le cas clinique spécifique basé sur l'ID
        from sqlalchemy import text
        
        # Vérifier si le cas existe (structure réelle)
        try:
            case_query = text("""
                SELECT 
                    id, code_fultang, 
                    presentation_clinique, 
                    donnees_paracliniques, 
                    medicaments_prescrits, 
                    pathologie_principale_id, 
                    pathologies_secondaires_ids,
                    niveau_difficulte, 
                    evolution_patient
                FROM cas_cliniques_enrichis
                WHERE id = :case_id
            """)
            clinical_case = db.execute(case_query, {"case_id": case_id}).fetchone()
        except Exception as e:
            raise HTTPException(
                status_code=500, 
                detail=f"Erreur de lecture de la base de données: {str(e)}"
            )
        
        if not clinical_case:
            raise HTTPException(
                status_code=404, 
                detail=f"Aucun cas clinique trouvé avec l'ID {case_id}"
            )
        
        # 2. Construire le contexte pour que le LLM joue le rôle du patient
        patient_context = build_patient_context(clinical_case, req.prompt)
        
        # 3. Appeler le LLM pour qu'il réponde comme un patient
        patient_response = call_llm_patient(patient_context)
        
        # Extraire le titre de l'histoire médicale
        presentation = clinical_case.presentation_clinique or {}
        case_title = presentation.get('histoire_maladie', f'Cas {case_id}')[:50]  # Limiter à 50 caractères
        
        return {
            "response": patient_response, 
            "case_id": case_id,
            "case_title": case_title,
            "patient_role": "active",
            "pathology_id": clinical_case.pathologie_principale_id,
            "difficulty_level": clinical_case.niveau_difficulte,
            "secondary_pathologies": clinical_case.pathologies_secondaires_ids
        }

    except Exception as e:
        error_msg = f"Erreur lors de la simulation du patient: {str(e)}"
        print(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)
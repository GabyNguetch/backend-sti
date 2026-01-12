# FICHIER: D:\5GI\STI\Backend\app\api\v1\endpoints\chat2.py
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.request import SimulationRequest
from app.database.connection import SessionLocal
from app.services.clinical_rag import build_patient_context
from app.core.llm_client import call_llm_patient
from app.services.evaluation_service import evaluate_student_performance

router = APIRouter()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/{case_id}")
async def simulation_controller(case_id: int, req: SimulationRequest = Body(...), db: Session = Depends(get_db)):
    
    # 1. MODE GRADE
    if req.mode == 'grade':
        try:
            # Importation dynamique ou via service déjà créé
            return await evaluate_student_performance(
                db=db, case_id=case_id, learner_id=req.learner_id,
                diagnosis=req.userDiagnosis or "", prescription=req.userPrescription or "",
                messages=req.messages or []
            )
        except Exception as e:
            print(f"Eval Error: {e}")
            return {"score": 0, "feedback": f"Erreur critique: {str(e)}", "diagnosisStatus": "incorrect"}

    # 2. MODE CHAT / HINT / ANALYZE (Redirections pour simplicité ou traitement direct)
    
    # --- RAG CHAT ---
    try:
        # Chargement intelligent du cas
        # Essaie d'abord la table enrichie
        sql = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :cid")
        case = db.execute(sql, {"cid": case_id}).mappings().fetchone()
        
        # Fallback ancienne table
        if not case:
            sql = text("SELECT * FROM cas_cliniques WHERE id = :cid")
            case = db.execute(sql, {"cid": case_id}).mappings().fetchone()
            
        if not case:
            # Fallback Ultime: Mock pour éviter le crash si la DB est vide
            return {"content": "Erreur: Dossier patient introuvable en base."}

        # Déterminer le prompt utilisateur
        user_prompt = req.prompt
        if not user_prompt and req.messages:
            # Récupérer le dernier message du 'doctor'
            for msg in reversed(req.messages):
                s = msg.get('sender') if isinstance(msg, dict) else getattr(msg, 'sender', '')
                t = msg.get('text') if isinstance(msg, dict) else getattr(msg, 'text', '')
                if s == 'doctor':
                    user_prompt = t
                    break
        
        if not user_prompt: 
            return {"content": "..."} # Silence patient

        # Création contexte RAG
        context = build_patient_context(case, user_prompt)
        
        # Appel LLM Patient
        answer = call_llm_patient(context)
        
        return {
            "content": answer,
            "case_id": case_id
        }

    except Exception as e:
        print(f"Chat Error: {e}")
        return {"content": "(Le patient semble inconscient ou indisponible. Erreur système.)"}
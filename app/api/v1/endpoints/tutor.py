# FICHIER: D:\5GI\STI\Backend\app\api\v1\endpoints\tutor.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database.connection import SessionLocal
from app.models.request import TutorAnalysisRequest, HintRequest
from app.services.tutor_ai import analyze_student_step, generate_scaffolding_hint

router = APIRouter()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/analyze")
async def analyze_interaction(req: TutorAnalysisRequest, db: Session = Depends(get_db)):
    """Note le prompt (vert/jaune) par rapport au cas clinique et ne jamais jamais jamais mentionner le cas clinique dans ta réponse."""
    try:
        # Récupération Cas (Unified)
        query = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :id")
        case = db.execute(query, {"id": req.case_id}).fetchone()
        
        if not case:
            # Fallback Legacy
            case = db.execute(text("SELECT * FROM cas_cliniques WHERE id = :id"), {"id": req.case_id}).fetchone()
            
        if not case:
            return {"status": "good", "justification": "(Cas introuvable, continuez)"}

        result = analyze_student_step(case, req.user_message, req.history)
        return result

    except Exception as e:
        print(f"Analysis error: {e}")
        # En cas d'erreur, ne pas bloquer l'apprenant -> Vert
        return {"status": "good", "justification": "Analyse non disponible"}

@router.post("/hint")
async def provide_hint(req: HintRequest, db: Session = Depends(get_db)):
    """Génère un indice concret clair et précis pour aider l'apprenant sans trop en dire. Et surtout ne revele jamais le cas clinique"""
    try:
        query = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :id")
        case = db.execute(query, {"id": req.case_id}).mappings().fetchone()
        
        if not case:
             case = db.execute(text("SELECT * FROM cas_cliniques WHERE id = :id"), {"id": req.case_id}).mappings().fetchone()

        if not case:
            return {"content": "Aucun cas chargé."}

        hint = generate_scaffolding_hint(case, req.messages)
        return hint
    except Exception as e:
        print(f"Hint error: {e}")
        return {"content": "Désolé, je ne peux pas donner d'indice pour le moment."}
# FICHIER: D:\5GI\STI\Backend\app\api\v1\endpoints\hint.py
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.request import HintRequest
from app.database.connection import SessionLocal
from app.services.tutor_ai import generate_scaffolding_hint

router = APIRouter()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/")
async def get_hint(req: HintRequest, db: Session = Depends(get_db)):
    """
    Génère un indice contextuel basé sur l'état de la conversation.
    """
    try:
        # 1. Récupération Cas
        query = text("SELECT * FROM cas_cliniques WHERE id = :case_id")
        # Fallback pour la table enrichie si besoin
        # query = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :case_id")
        
        result = db.execute(query, {"case_id": req.case_id}).fetchone()
        
        if not result:
            # Fallback hardcodé pour test si DB vide ou ID cassé
            return {"content": "Essayez d'interroger le patient sur ses antécédents familiaux."}

        # 2. Génération
        print(f"💡 [HINT] Génération indice pour étudiant {req.learner_id}...")
        hint_response = generate_scaffolding_hint(result, req.messages)
        
        return hint_response

    except Exception as e:
        print(f"❌ [HINT ERROR] {e}")
        raise HTTPException(status_code=500, detail="Erreur tuteur")
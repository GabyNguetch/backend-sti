# FICHIER: D:\5GI\STI\Backend\app\api\v1\endpoints\evaluate.py
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.models.request import EvaluationRequest
from app.database.connection import SessionLocal
# On importe depuis evaluation_service directement
from app.services.evaluation_service import evaluate_student_performance

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/")
async def evaluate_student(req: EvaluationRequest, db: Session = Depends(get_db)):
    try:
        print(f"🤖 [ROUTE /evaluate] Appel pour le cas {req.case_id}")
        
        # On passe directement au service
        result = await evaluate_student_performance(
            db=db,
            case_id=req.case_id,
            learner_id=req.learner_id,
            diagnosis=req.user_diagnosis,
            prescription=req.user_prescription,
            messages=req.messages
        )
        return result

    except Exception as e:
        print(f"❌ [EVAL ROUTE ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
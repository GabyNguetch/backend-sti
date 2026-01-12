# FICHIER: D:\5GI\STI\Backend\app\api\v1\endpoints\tools.py
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database.connection import SessionLocal
from app.models.request import ExamRequest
import json
import time

router = APIRouter()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@router.post("/exam")
async def perform_exam(req: ExamRequest, db: Session = Depends(get_db)):
    """
    Retourne le résultat d'un examen médical (biologie, imagerie, clinique).
    """
    try:
        # 1. Charger les données du cas
        query = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :case_id")
        case = db.execute(query, {"case_id": req.case_id}).mappings().fetchone()
        
        if not case:
            # Fallback legacy table
            case = db.execute(text("SELECT * FROM cas_cliniques WHERE id = :case_id"), {"case_id": req.case_id}).mappings().fetchone()
            if not case:
                raise HTTPException(404, "Cas introuvable")

        # 2. Chercher dans les données JSON (structure nouvelle)
        exam_name_lower = req.exam_name.lower()
        resultat = None
        
        # Structure enrichie (paraclinique)
        if hasattr(case, 'donnees_paracliniques') and case.donnees_paracliniques:
            paraclinique = case.donnees_paracliniques if isinstance(case.donnees_paracliniques, dict) else json.loads(case.donnees_paracliniques)
            
            # Recherche intelligente dans la liste d'examens (si présente) ou champs texte
            # Supposons une structure type { "examens": [{"nom": "NFS", "resultat": "..."}] }
            if "examens" in paraclinique and isinstance(paraclinique["examens"], list):
                for ex in paraclinique["examens"]:
                    if ex.get("nom", "").lower() in exam_name_lower or exam_name_lower in ex.get("nom", "").lower():
                        resultat = ex.get("resultat", "Normal")
                        break
        
        # Structure Legacy (colonnes texte)
        if not resultat and hasattr(case, 'examens') and case.examens:
            # Parsing rudimentaire si texte libre
            if exam_name_lower in str(case.examens).lower():
                resultat = str(case.examens) # On renvoie tout le bloc si pas précis
        
        # 3. Génération dynamique si non trouvé (Optionnel, via LLM pour être pro)
        if not resultat:
            from app.core.llm_client import call_llm
            diag = getattr(case, 'diagnostic', 'Pathologie inconnue')
            prompt = f"""
            Génère un résultat d'examen médical RÉALISTE, CLAIR et PROFESSIONNEL.
            Contexte patient : Ce patient a "{diag}".
            Examen demandé : {req.exam_name}
            Raison : {req.exam_reason or "Non spécifiée"}
            
            Si l'examen est pertinent pour le diagnostic, donne un résultat pathologique cohérent.
            Sinon, donne un résultat "Dans les normes".
            
            Format: Texte brut professionnel, style compte-rendu médical.
            """
            resultat = call_llm(prompt)

        return {
            "exam_name": req.exam_name,
            "resultat": resultat,
            "timestamp": time.strftime("%H:%M")
        }

    except Exception as e:
        print(f"Exam Error: {e}")
        raise HTTPException(500, detail=str(e))
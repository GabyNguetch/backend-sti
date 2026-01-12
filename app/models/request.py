from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any

class ChatRequest(BaseModel):
    prompt: str

# Message simple pour l'historique
class MessageHistory(BaseModel):
    sender: str
    text: str
    time: str

class Message(BaseModel):
    sender: str
    text: str

class SimulationRequest(BaseModel):
    # Mode de fonctionnement: "chat" (par défaut) ou "grade"
    mode: str = "chat"
    
    # Pour le mode Chat
    prompt: Optional[str] = None
    messages: Optional[List[Any]] = None  # Historique
    
    # Pour le mode Grade
    userDiagnosis: Optional[str] = None
    userPrescription: Optional[str] = None
    
    # Contexte
    learner_id: Optional[str] = Field(default="1", description="ID de l'étudiant (string ou int)")
    
    class Config:
        from_attributes = True



class EvaluationRequest(BaseModel):
    case_id: int
    learner_id: str
    messages: List[MessageHistory] # L'historique de la conversation
    user_diagnosis: str
    user_prescription: str

class HintRequest(BaseModel):
    case_id: int
    learner_id: str
    messages: List[MessageHistory] # Pour que le tuteur sache ce qui a déjà été dit
    
    class Config:
        from_attributes = True


class TutorAnalysisRequest(BaseModel):
    """Pour vérifier si la question de l'apprenant est pertinente (Vert/Jaune)"""
    case_id: int
    user_message: str # La dernière question posée
    history: List[Dict[str, Any]] # Contexte

class ExamRequest(BaseModel):
    """Pour générer un résultat d'examen"""
    case_id: int
    exam_name: str
    exam_reason: Optional[str] = None
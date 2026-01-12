from fastapi import APIRouter

from app.api.v1.endpoints import hint

from .endpoints import chat
from .endpoints import chat2
from .endpoints import evaluate
from .endpoints import tutor
from .endpoints import tools


router = APIRouter()
router.include_router(chat.router, prefix="/chat", tags=["Chat"])
router.include_router(chat.router, prefix="/chat2", tags=["Simulation"])
router.include_router(evaluate.router, prefix="/evaluate", tags=["Evaluation"])
router.include_router(hint.router, prefix="/hint", tags=["Tutorat"])

# Routes outils & tuteurs
router.include_router(tutor.router, prefix="/tutor", tags=["Tutor & Hints"])
router.include_router(tools.router, prefix="/tools", tags=["Clinical Tools"])
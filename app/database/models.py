from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from app.database.connection import Base

# Module Expert - Entités de base
class Pathology(Base):
    __tablename__ = "pathologies"
    
    id = Column(Integer, primary_key=True, index=True)
    code_icd10 = Column(String, unique=True, index=True)
    nom_fr = Column(Text)
    categorie = Column(Text)
    prevalence_cameroun = Column(Float)
    niveau_gravite = Column(Integer)
    embedding_vector = Column(JSONB)

class Symptom(Base):
    __tablename__ = "symptomes"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(Text, unique=True)
    categorie = Column(Text)
    questions_anamnese = Column(JSONB)
    signes_alarme = Column(Boolean)
    embedding_vector = Column(JSONB)

class Medication(Base):
    __tablename__ = "medicaments"
    
    id = Column(Integer, primary_key=True, index=True)
    dci = Column(Text)
    nom_commercial = Column(Text)
    classe_therapeutique = Column(Text)
    cout_moyen_fcfa = Column(Float)

class MedicalImage(Base):
    __tablename__ = "images_medicales"
    
    id = Column(Integer, primary_key=True, index=True)
    fichier_url = Column(Text)
    type_examen = Column(Text)
    signes_radiologiques = Column(JSONB)
    pathology_id = Column(Integer)

# Module Expert - Relations intelligentes
class PathologySymptom(Base):
    __tablename__ = "pathologie_symptomes"
    
    id = Column(Integer, primary_key=True, index=True)
    pathology_id = Column(Integer)
    symptom_id = Column(Integer)
    probabilite = Column(Float)
    importance_diagnostique = Column(Float)

class TreatmentPathology(Base):
    __tablename__ = "traitements_pathologies"
    
    id = Column(Integer, primary_key=True, index=True)
    pathology_id = Column(Integer)
    medication_id = Column(Integer)
    efficacite_taux = Column(Float)
    type_traitement = Column(Text)

# Module Expert - Scénarios (nouveau nom pour cas_cliniques)
class ClinicalCaseEnriched(Base):
    __tablename__ = "cas_cliniques_enrichis"
    
    id = Column(Integer, primary_key=True, index=True)
    code_fultang = Column(Text)
    presentation_clinique = Column(JSONB)
    donnees_paracliniques = Column(JSONB)
    medicaments_prescrits = Column(JSONB)
    pathology_principale_id = Column(Integer)
    pathologies_secondaires_ids = Column(ARRAY(Integer))
    images_associees_ids = Column(ARRAY(Integer))
    competences_requises = Column(JSONB)
    # Champs pour compatibilité ascendante
    titre = Column(Text)
    contexte = Column(Text)
    symptomes = Column(Text)
    diagnostic = Column(Text)
    examens = Column(Text)
    traitement = Column(Text)
    suivi = Column(Text)
    content = Column(Text)
    embedding = Column(JSONB)

# Module Pédagogique
class ClinicalCompetency(Base):
    __tablename__ = "competences_cliniques"
    
    id = Column(Integer, primary_key=True, index=True)
    code_competence = Column(Text, unique=True)
    categorie = Column(Text)
    niveau_bloom = Column(Integer)

class CompetencyPrerequisite(Base):
    __tablename__ = "prerequis_competences"
    
    id = Column(Integer, primary_key=True, index=True)
    competence_id = Column(Integer)
    prerequis_id = Column(Integer)

# Module Apprenant
class Learner(Base):
    __tablename__ = "learners"
    
    id = Column(Integer, primary_key=True, index=True)
    matricule = Column(Text, unique=True)
    niveau_etudes = Column(Text)
    preferences = Column(JSONB)

class LearnerCompetencyMastery(Base):
    __tablename__ = "learner_competency_mastery"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer)
    competence_id = Column(Integer)
    mastery_level = Column(Float)
    confidence = Column(Float)

class LearnerCognitiveProfile(Base):
    __tablename__ = "learner_cognitive_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer)
    vitesse_assimilation = Column(Float)
    retention_rate = Column(Float)

class LearnerAffectiveState(Base):
    __tablename__ = "learner_affective_states"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer)
    stress_level = Column(Float)
    motivation = Column(Float)
    frustration = Column(Float)
    timestamp = Column(Text)

# Module Suivi & Orchestration
class SimulationSession(Base):
    __tablename__ = "simulation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer)
    case_id = Column(Integer)
    score_final = Column(Float)
    temps_total = Column(Float)
    timestamp = Column(Text)

class InteractionLog(Base):
    __tablename__ = "interaction_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer)
    timestamp = Column(Text)
    action_type = Column(Text)
    response_latency = Column(Float)

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer)
    sender = Column(Text)
    content = Column(Text)
    sentiment_analyse = Column(JSONB)
    timestamp = Column(Text)

# Module Tuteur
class TutorDecision(Base):
    __tablename__ = "tutor_decisions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer)
    strategy_used = Column(Text)
    rationale = Column(Text)
    timestamp = Column(Text)

class LearningPath(Base):
    __tablename__ = "learning_paths"
    
    id = Column(Integer, primary_key=True, index=True)
    learner_id = Column(Integer)
    ordered_case_ids = Column(ARRAY(Integer))
    last_updated = Column(Text)

# Alias pour compatibilité ascendante
ClinicalCase = ClinicalCaseEnriched

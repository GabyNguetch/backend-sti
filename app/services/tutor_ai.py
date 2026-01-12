# FICHIER: D:\5GI\STI\Backend\app\services\tutor_ai.py
import json
from app.core.llm_client import call_llm

def clean_llm_json(response_text: str):
    import re
    if "```" in response_text:
        match = re.search(r"```json\s*(.*?)\s*```", response_text, re.DOTALL)
        if not match:
            match = re.search(r"```\s*(.*?)\s*```", response_text, re.DOTALL)
        return match.group(1) if match else response_text
    return response_text

def analyze_student_step(clinical_case, user_question: str, history: list) -> dict:
    """
    Analyse si la question de l'étudiant est pertinente pour le diagnostic.
    Retourne 'good' (Vert) ou 'warning' (Jaune) avec une justification.
    """
    
    # Données Vérité
    diag = getattr(clinical_case, 'diagnostic', 'Non spécifié')
    presentation = getattr(clinical_case, 'presentation_clinique', {})
    
    if not diag and isinstance(presentation, dict):
        diag = presentation.get('diagnostic_attendu', 'Inconnu')

    prompt = f"""
    Agis comme un Superviseur Médical Senior évaluant un externe en médecine. ET SURTOUT NE DONNE JAMAIS LE NOM DU CAS CLINIQUE JAMAIS JAMAIS.
    
    CAS CLINIQUE :
    Diagnostic Réel : {diag}
    Contexte : {getattr(clinical_case, 'contexte', '') or presentation}
    
    DERNIÈRE QUESTION POSÉE PAR L'ÉTUDIANT :
    "{user_question}"
    
    TA MISSION :
    Détermine si cette question aide à se rapprocher du bon diagnostic ou à éliminer un diagnostic différentiel grave.
    
    RÈGLES D'ÉVALUATION :
    - "good" (Vert) : Question pertinente, logique, utile (anamnèse, risque, sémiologie).
    - "warning" (Jaune) : Question hors-sujet, prématurée, dangereuse ou répétitive.
    
    FORMAT JSON ATTENDU :
    {{
      "status": "good" | "warning",
      "justification": "Explication pédagogique courte (max 15 mots) pour l'étudiant."
    }}
    """
    
    try:
        raw_res = call_llm(prompt)
        json_res = json.loads(clean_llm_json(raw_res))
        return json_res
    except Exception as e:
        print(f"Erreur analyse tuteur: {e}")
        return {"status": "good", "justification": "Continuez."} # Fallback positif

def generate_scaffolding_hint(clinical_case, messages: list) -> dict:
    """
    Génère un indice pédagogique.
    """
    
    diag = getattr(clinical_case, 'diagnostic', 'Inconnu')
    presentation = getattr(clinical_case, 'presentation_clinique', {}) or {}
    
    transcript = "\n".join([f"- {m.get('sender', 'user')}: {m.get('text', '')}" for m in messages[-10:]])

    prompt = f"""
    Tu es un Tuteur Médical (Professeur) bienveillant mais énigmatique.
    
    CAS : Diagnostic = {diag}
    CONTEXTE : {str(presentation)[:500]}
    
    CONVERSATION RÉCENTE :
    {transcript}
    
    TA TÂCHE :
    L'étudiant demande de l'aide. Donne-lui un INDICE SUBTIL.
    Ne donne JAMAIS LE NOM DU CAS CLINIQUE JAMAIS JAMAIS. Oriente-le vers une dimension inexplorée (Antécédents ? Constantes ? Facteurs de risque ? Caractéristique douleur ?).
    
    Réponds juste le texte de l'indice. Court (1 phrase).
    """

    try:
        hint_text = call_llm(prompt)
        return {"content": hint_text.strip().replace('"', '')}
    except Exception as e:
        return {"content": "Essayez de synthétiser les informations déjà recueillies."}
# FICHIER: D:\5GI\STI\Backend\app\services\evaluation_service.py
import json
import re
from app.core.llm_client import call_llm

def clean_llm_json(response_text: str):
    """Nettoie la réponse du LLM pour extraire le JSON valide."""
    if "```" in response_text:
        match = re.search(r"```json\s*(.*?)\s*```", response_text, re.DOTALL)
        if match: return match.group(1)
        match = re.search(r"```\s*(.*?)\s*```", response_text, re.DOTALL)
        if match: return match.group(1)
    return response_text.strip()

async def evaluate_student_performance(
    db, 
    case_id: int, 
    learner_id: str, 
    diagnosis: str, 
    prescription: str, 
    messages: list
) -> dict:
    """
    Évaluation pédagogique complète d'une copie d'étudiant en médecine.
    Simule un professeur chevronné avec expertise clinique et pédagogique.
    """
    try:
        from sqlalchemy import text
        
        # 1. RÉCUPÉRATION DES DONNÉES DE RÉFÉRENCE
        query = text("SELECT * FROM cas_cliniques_enrichis WHERE id = :case_id")
        case_data = db.execute(query, {"case_id": case_id}).mappings().fetchone()
        
        if not case_data:
            query_old = text("SELECT * FROM cas_cliniques WHERE id = :case_id")
            case_data = db.execute(query_old, {"case_id": case_id}).mappings().fetchone()

        if not case_data:
            return {
                "score": 0, 
                "feedback": "Cas clinique introuvable dans la base de données.", 
                "diagnosisStatus": "incorrect",
                "missedSteps": ["Données de référence manquantes"]
            }

        # Extraction des données de référence
        diagnostic_attendu = case_data.get("diagnostic") or case_data.get("diagnostic_attendu") or "Non spécifié"
        traitement_attendu = case_data.get("traitement") or case_data.get("traitement_attendu") or "Non spécifié"
        presentation_clinique = case_data.get("presentation_clinique") or {}
        
        # 2. RECONSTRUCTION DE L'HISTORIQUE D'INTERROGATOIRE
        transcript = "\n".join([
            f"{'ÉTUDIANT' if hasattr(m, 'sender') and m.sender.lower() in ['user', 'étudiant', 'student'] else 'PATIENT'}: {m.text if hasattr(m, 'text') else str(m)}"
            for m in messages
        ])

        # 3. CONSTRUCTION DU PROMPT PÉDAGOGIQUE EXPERT
        prompt = f"""# CONTEXTE PROFESSIONNEL
Vous êtes un Professeur de Médecine avec 25 ans d'expérience en enseignement clinique et en évaluation pédagogique. Vous maîtrisez parfaitement :
- Le raisonnement clinique hypothético-déductif
- Les grilles d'évaluation OSCE (Objective Structured Clinical Examination)
- La taxonomie de Bloom appliquée à l'enseignement médical
- Les compétences CanMEDS (Expert médical, Communicateur, Collaborateur, etc.)

Votre mission : évaluer de manière JUSTE, CONSTRUCTIVE et RIGOUREUSE la performance d'un étudiant en médecine sur un cas clinique.

---

## DONNÉES DU CAS CLINIQUE (CORRIGÉ TYPE)

**Cas #{case_id}**

### Diagnostic Attendu (Gold Standard)
{diagnostic_attendu}

### Traitement de Référence
{traitement_attendu}

### Présentation Clinique Initiale
{json.dumps(presentation_clinique, indent=2, ensure_ascii=False) if presentation_clinique else "Données non disponibles"}

---

## COPIE DE L'ÉTUDIANT

### Diagnostic Proposé
"{diagnosis}"

### Prescription Rédigée
"{prescription}"

### Historique de l'Interrogatoire Médical
```
{transcript[:2500]}
```
{f"... (extrait tronqué, {len(transcript) - 2500} caractères supplémentaires)" if len(transcript) > 2500 else ""}

---

## GRILLE D'ÉVALUATION (Barème sur 20 points)

Évaluez selon ces 5 domaines de compétence :

### 1. Démarche Diagnostique (8 points)
- **Exactitude du diagnostic principal** (4 pts)
  - Diagnostic correct et complet : 4 pts
  - Diagnostic partiellement correct ou incomplet : 2 pts
  - Diagnostic erroné mais hypothèse défendable : 1 pt
  - Hors sujet ou dangereux : 0 pt

- **Raisonnement clinique démontré** (4 pts)
  - Interrogatoire structuré (OPQRST, antécédents, facteurs de risque) : 2 pts
  - Élimination des diagnostics différentiels pertinents : 2 pts

### 2. Qualité de l'Interrogatoire (4 points)
- Questions pertinentes et ciblées : 2 pts
- Exploration exhaustive des symptômes : 1 pt
- Absence de questions inutiles/répétitives : 1 pt

### 3. Prescription Thérapeutique (5 points)
- Conformité avec le traitement de référence : 3 pts
- Sécurité (contre-indications, posologie) : 1 pt
- Justification pharmacologique : 1 pt

### 4. Raisonnement Médical Global (2 points)
- Cohérence entre anamnèse → diagnostic → traitement : 1 pt
- Prise en compte du contexte patient : 1 pt

### 5. Communication Médicale (1 point)
- Clarté et professionnalisme des échanges : 1 pt

---

## CONSIGNES DE CORRECTION

1. **Bienveillance pédagogique** : Valorisez les bonnes démarches même si le résultat final est imparfait
2. **Feedback constructif** : Identifiez précisément les lacunes ET comment les corriger
3. **Pas de piège** : Si plusieurs diagnostics sont défendables, acceptez-les avec justification
4. **Sécurité avant tout** : Pénalisez lourdement les erreurs mettant en danger le patient

---

## FORMAT DE RÉPONSE OBLIGATOIRE

Retournez UNIQUEMENT un objet JSON valide (sans markdown, sans commentaire) :

```json
{{
  "score": <nombre entre 0 et 20>,
  "feedback": "<Commentaire pédagogique en 3-5 phrases : 
               1) Ce qui est bien fait
               2) Les erreurs/manques identifiés
               3) Conseil d'amélioration concret>",
  "diagnosisStatus": "<'correct' | 'partial' | 'incorrect'>",
  "missedSteps": [
    "Étape manquée 1 (ex: 'N'a pas recherché les antécédents cardiovasculaires')",
    "Étape manquée 2",
    "..."
  ],
  "strengths": [
    "Point fort 1 (ex: 'Interrogatoire structuré selon OPQRST')",
    "Point fort 2"
  ],
  "detailedScoring": {{
    "diagnostic": <note sur 8>,
    "interrogatoire": <note sur 4>,
    "prescription": <note sur 5>,
    "raisonnement": <note sur 2>,
    "communication": <note sur 1>
  }}
}}
```

**IMPORTANT** : Votre réponse doit être un JSON pur, sans texte avant ou après, sans balises markdown.
"""

        # 4. APPEL AU MODÈLE LLM
        llm_raw_response = call_llm(prompt)
        
        # 5. PARSING ET VALIDATION
        cleaned_json = clean_llm_json(llm_raw_response)
        evaluation_result = json.loads(cleaned_json)
        
        # Validation de la structure
        required_fields = ["score", "feedback", "diagnosisStatus"]
        if not all(field in evaluation_result for field in required_fields):
            raise ValueError("Réponse LLM incomplète - champs manquants")
        
        # Normalisation du score
        evaluation_result["score"] = max(0, min(20, evaluation_result["score"]))
        
        return evaluation_result

    except json.JSONDecodeError as e:
        print(f"❌ Erreur Parsing JSON: {str(e)}")
        print(f"Réponse brute LLM: {llm_raw_response[:500]}...")
        return {
            "score": 0,
            "feedback": "Erreur technique : impossible d'analyser la réponse du correcteur IA. Veuillez réessayer.",
            "diagnosisStatus": "incorrect",
            "missedSteps": ["Erreur de parsing de la correction"]
        }
    
    except Exception as e:
        print(f"❌ Erreur Critique Eval Service: {str(e)}")
        return {
            "score": 0,
            "feedback": f"Erreur système lors de l'évaluation : {str(e)}. Contactez l'administrateur si le problème persiste.",
            "diagnosisStatus": "incorrect",
            "missedSteps": ["Erreur système"],
            "error_details": str(e)
        }
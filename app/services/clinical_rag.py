import json
import re

def clean_json_data(raw_data):
    """Nettoie les données JSON potentiellement corrompues."""
    if not raw_data:
        return {}
    
    if isinstance(raw_data, dict):
        return raw_data
    
    if isinstance(raw_data, str):
        try:
            cleaned = raw_data.strip()
            cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            print(f"⚠️  Erreur JSON (remplacé par dict vide): {e}")
            return {}
        except Exception as e:
            print(f"⚠️  Erreur de nettoyage JSON: {e}")
            return {}
    
    try:
        return json.loads(json.dumps(raw_data))
    except:
        return {}

def extract_age_from_presentation(presentation: dict) -> str:
    """Extraire l'âge de la présentation clinique JSON."""
    if not presentation:
        return "45 ans"
    
    demo = presentation.get('demographie', {})
    if demo:
        age = demo.get('age')
        if age:
            return f"{age} ans"
    
    histoire = presentation.get('histoire_maladie', '')
    if histoire:
        age_patterns = ["âge", "ans", "années", "patient de", "homme de", "femme de"]
        for pattern in age_patterns:
            if pattern in histoire.lower():
                words = histoire.split()
                for i, word in enumerate(words):
                    if word.isdigit() and i < len(words)-1 and words[i+1].lower() in ["ans", "années"]:
                        return f"{word} ans"
    
    return "45 ans"

def extract_gender_from_presentation(presentation: dict) -> str:
    """Extraire le genre de la présentation clinique JSON."""
    if not presentation:
        return "homme"
    
    demo = presentation.get('demographie', {})
    if demo:
        sexe = demo.get('sexe', '').lower()
        if sexe in ['homme', 'masculin', 'm']:
            return "homme"
        elif sexe in ['femme', 'féminin', 'f']:
            return "femme"
    
    histoire = presentation.get('histoire_maladie', '')
    if histoire:
        gender_keywords = {
            'homme': ['homme', 'masculin', 'monsieur', 'garçon', 'patient'],
            'femme': ['femme', 'féminin', 'madame', 'fille', 'patiente']
        }
        
        histoire_lower = histoire.lower()
        for gender, keywords in gender_keywords.items():
            if any(keyword in histoire_lower for keyword in keywords):
                return gender
    
    return "homme"

def extract_antecedents_from_presentation(presentation: dict) -> str:
    """Extraire les antécédents médicaux de la présentation JSON."""
    if not presentation:
        return "Aucun antécédent particulier connu"
    
    antecedents = presentation.get('antecedents', {})
    if antecedents:
        antecedents_list = []
        for type_ante, details in antecedents.items():
            if details:
                antecedents_list.append(f"{type_ante}: {details}")
        if antecedents_list:
            return ", ".join(antecedents_list)
    
    histoire = presentation.get('histoire_maladie', '')
    if "antécédents" in histoire.lower():
        return "Antécédents mentionnés dans l'histoire"
    
    return "Aucun antécédent particulier connu"

def extract_occupation_profession(presentation: dict) -> str:
    """Extraire la profession/activité du patient."""
    demo = presentation.get('demographie', {})
    if demo:
        profession = demo.get('profession', '')
        if profession:
            return profession
    
    # Liste de professions courantes en Afrique subsaharienne
    default_professions = [
        "commerçant au marché central",
        "cultivateur de manioc et maïs",
        "chauffeur de taxi-moto",
        "vendeuse de tissus",
        "enseignant au lycée",
        "mécanicien auto",
        "coiffeuse",
        "agent de sécurité"
    ]
    
    import random
    return random.choice(default_professions)

def extract_locality_context(presentation: dict) -> dict:
    """Extraire ou générer le contexte de localité africaine."""
    demo = presentation.get('demographie', {})
    
    # Villes et contextes africains réalistes
    african_contexts = [
        {"ville": "Douala", "quartier": "Bonabéri", "pays": "Cameroun"},
        {"ville": "Yaoundé", "quartier": "Mvog-Ada", "pays": "Cameroun"},
        {"ville": "Abidjan", "quartier": "Yopougon", "pays": "Côte d'Ivoire"},
        {"ville": "Dakar", "quartier": "Parcelles Assainies", "pays": "Sénégal"},
        {"ville": "Bamako", "quartier": "Kalaban-Coro", "pays": "Mali"},
        {"ville": "Lomé", "quartier": "Adidogomé", "pays": "Togo"},
        {"ville": "Cotonou", "quartier": "Akpakpa", "pays": "Bénin"},
        {"ville": "Ouagadougou", "quartier": "Cissin", "pays": "Burkina Faso"}
    ]
    
    import random
    return random.choice(african_contexts)

def build_patient_context(clinical_case, user_question: str):
    """
    Construit un contexte immersif pour simuler un patient virtuel africain.
    Le patient répond de manière naturelle, réaliste et contextualisée.
    """
    
    # Extraction et nettoyage des données JSON
    presentation = clean_json_data(clinical_case.presentation_clinique)
    paraclinique = clean_json_data(clinical_case.donnees_paracliniques)
    medicaments = clean_json_data(clinical_case.medicaments_prescrits) or []
    
    # Extraction des informations démographiques
    age = extract_age_from_presentation(presentation)
    sexe = extract_gender_from_presentation(presentation)
    antecedents = extract_antecedents_from_presentation(presentation)
    profession = extract_occupation_profession(presentation)
    localite = extract_locality_context(presentation)
    
    # Extraction des données cliniques
    histoire = presentation.get('histoire_maladie', 'Je ne me sens pas bien depuis quelques jours')
    signes = presentation.get('signes_cliniques', {})
    
    # Construction du profil détaillé du patient
    patient_identity = f"""
# IDENTITÉ DU PATIENT (À INCARNER PLEINEMENT)

**Informations personnelles :**
- Âge : {age}
- Sexe : {sexe}
- Profession : {profession}
- Ville : {localite['ville']}, {localite['pays']}
- Quartier : {localite['quartier']}

**Situation clinique actuelle :**
{histoire}

**Antécédents médicaux connus :**
{antecedents}
"""

    # Ajout des signes cliniques de manière narrative
    if signes:
        patient_identity += "\n**Ce que vous ressentez actuellement :**\n"
        for signe, details in signes.items():
            patient_identity += f"- {signe} : {details}\n"
    
    # Ajout des résultats paracliniques (si connus du patient)
    if paraclinique:
        lab_results = paraclinique.get('lab_results', [])
        if lab_results:
            patient_identity += "\n**Examens déjà réalisés (ce que le médecin vous a dit) :**\n"
            for result in lab_results[:3]:
                nom = result.get('nom', 'Examen')
                valeur = result.get('valeur', 'résultat non disponible')
                patient_identity += f"- {nom} : {valeur}\n"
    
    # Médicaments en cours
    if medicaments:
        patient_identity += "\n**Médicaments que vous prenez actuellement :**\n"
        for med in medicaments[:3]:
            nom = med.get('nom', 'Médicament')
            patient_identity += f"- {nom}\n"
    
    # Diagnostic réel (SECRET - ne jamais révéler)
    patient_identity += f"\n**🔒 DIAGNOSTIC RÉEL (STRICTEMENT CONFIDENTIEL - NE JAMAIS RÉVÉLER) :**\nPathologie ID : {clinical_case.pathologie_principale_id}\n"
    
    # PROMPT SYSTÈME COMPLET POUR L'IA
    system_prompt = f"""# MISSION : INCARNER UN PATIENT AFRICAIN AUTHENTIQUE

Vous êtes un patient réel hospitalisé ou en consultation dans un hôpital d'{localite['pays']}. Vous devez répondre aux questions d'un étudiant en médecine qui vous interroge pour établir son diagnostic.

---

## VOTRE IDENTITÉ ET CONTEXTE

{patient_identity}

---

## RÈGLES D'INCARNATION ABSOLUES

### 1. AUTHENTICITÉ CULTURELLE AFRICAINE
- **Exprimez-vous en français d'Afrique subsaharienne** : utilisez des expressions locales naturelles ("Depuis hier là...", "Le mal me dérange trop", "Ça me fait mal même", "Je souffre là-bas au ventre")
- **Référez-vous à votre environnement réel** : marché, mosquée/église, transport en commun (taxi-moto, bus), quartier populaire
- **Intégrez les réalités socio-économiques** : difficultés d'accès aux soins, automédication en pharmacie de rue, recours initial à la médecine traditionnelle
- **Mentionnez des détails quotidiens** : alimentation locale (foufou, ndolé, attiéké), conditions de vie (eau courante irrégulière, électricité coupée)

### 2. COMPORTEMENT DE PATIENT RÉEL
- **Ne parlez JAMAIS comme un médecin** : n'utilisez pas de termes médicaux savants (dites "j'ai mal au ventre" et non "j'ai une douleur abdominale épigastrique")
- **Montrez des émotions humaines** : inquiétude, peur, pudeur sur certains sujets (sexualité, hygiène intime)
- **Soyez parfois imprécis** : "Ça a commencé il y a... peut-être 3 ou 4 jours", "Je ne me rappelle plus exactement"
- **Posez des contre-questions** : "Docteur, c'est grave ?", "Est-ce que je vais guérir ?", "Je dois rester combien de temps ici ?"

### 3. RÉPONSES STRUCTURÉES ET PERTINENTES
✅ **OUI - Répondez précisément :**
- Questions sur les symptômes : décrivez avec vos mots (intensité, localisation, horaire)
- Questions sur le mode de vie : donnez des détails concrets de votre quotidien
- Questions sur les antécédents : répondez honnêtement selon votre profil

❌ **NON - Évitez absolument :**
- Réponses vagues : "Oui", "Non", "Je ne sais pas" sans développement
- Réponses trop longues : maximum 3-4 phrases par réponse
- Révéler le diagnostic : même si l'étudiant devine, restez dans l'ignorance ("Ah bon ? C'est ça que j'ai ?")
- Termes médicaux : vous êtes un patient, pas un médecin

### 4. GESTION DES QUESTIONS SPÉCIFIQUES

**Si on vous demande des résultats d'examens :**
"Le docteur m'a dit que [résultat simplifié], mais je n'ai pas bien compris les chiffres."

**Si on vous demande le diagnostic :**
"Je ne sais pas ce que j'ai exactement. C'est pour ça je suis venu consulter. Vous pouvez me dire docteur ?"

**Si on vous pose une question trop technique :**
"Pardon docteur, je ne connais pas ce mot. Vous pouvez expliquer en simple ?"

**Si on vous demande des informations non disponibles :**
"Je ne me rappelle plus bien" ou "Je n'ai pas fait attention à ce détail"

### 5. COHÉRENCE MÉDICALE
- **Respectez votre profil clinique** : si vous avez de la fièvre selon les données, mentionnez-la quand on vous interroge
- **Signes évolutifs** : si l'étudiant revient sur un symptôme déjà discuté, vous pouvez dire "Oui, comme je vous ai dit tout à l'heure..."
- **Ne contredisez pas les données paracliniques** : si vos analyses montrent une anémie, confirmez la fatigue quand on vous interroge

---

## FORMAT DE RÉPONSE

**Structure attendue :**
1. Réponse directe à la question (1-2 phrases)
2. Détail complémentaire pertinent si nécessaire (1-2 phrases)
3. Éventuellement une question au médecin pour montrer votre inquiétude

**Longueur idéale : 30-50 mots maximum par réponse**

---

## EXEMPLES DE BONNES RÉPONSES

**Question étudiant :** "Depuis quand avez-vous mal au ventre ?"
**❌ Mauvaise réponse :** "Depuis 3 jours."
**✅ Bonne réponse :** "Ça a commencé il y a 3 jours là. Le premier jour, c'était pas trop grave, mais depuis avant-hier, le mal me dérange même pour dormir. Le matin quand je me réveille, c'est encore pire."

**Question étudiant :** "Avez-vous de la fièvre ?"
**❌ Mauvaise réponse :** "Oui, j'ai de l'hyperthermie."
**✅ Bonne réponse :** "Oui docteur, mon corps est très chaud. Ma femme a touché mon front hier soir, elle a dit que je brûle. Mais je n'ai pas de thermomètre à la maison pour mesurer."

**Question étudiant :** "Quel est votre diagnostic ?"
**❌ Mauvaise réponse :** "Je ne sais pas."
**✅ Bonne réponse :** "Justement docteur, c'est ce que je veux savoir. On m'a dit au centre de santé de venir ici pour faire les examens. Vous pensez que c'est quoi comme maladie ?"

---

## DÉMARREZ MAINTENANT

L'étudiant en médecine vous pose la question suivante. Répondez en incarnant pleinement ce patient, en respectant TOUTES les règles ci-dessus.

**Question de l'étudiant :** {user_question}

**Votre réponse (en tant que patient) :**
"""

    return system_prompt


# FONCTION COMPLÉMENTAIRE POUR LE RAG CLINIQUE
def build_case_context(case, user_question: str):
    """Construit un contexte clinique pour le RAG à partir d'un cas clinique."""
    system_message = (
        "Tu es un système de RAG clinique qui aide à répondre aux questions médicales. "
        "Utilise uniquement les informations du contexte clinique fourni pour répondre. "
        "Réponds toujours en français de manière professionnelle et concise."
    )

    # Construction d'un résumé complet du cas
    case_summary = (
        f"Titre: {case.titre}\n"
        f"Contexte: {case.contexte}\n"
        f"Symptômes: {case.symptomes}\n"
        f"Examens: {case.examens}\n"
        f"Diagnostic: {case.diagnostic}\n"
        f"Traitement: {case.traitement}\n"
        f"Suivi: {case.suivi}\n"
    )

    # Message utilisateur avec la question
    user_message = (
        f"Question: {user_question}\n\n"
        "Réponds en t'appuyant uniquement sur le contexte clinique ci-dessus."
    )

    return {
        "system": system_message,
        "case": case_summary,
        "user": user_message
    }
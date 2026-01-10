def build_case_context(case, user_question: str):
    """Construit un contexte clinique pour le RAG à partir d'un cas clinique."""
    system_message = (
        "Tu es un système de RAG clinique qui aide à répondre aux questions médicales. "
        "Utilise uniquement les informations du contexte clinique fourni pour répondre. "
        "Si la réponse n'est pas dans le contexte, dis que tu ne sais pas. "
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

def build_patient_context(clinical_case, user_question: str):
    """Construit un contexte pour que le LLM simule un patient virtuel à partir des données JSON."""
    import json
    import re
    
    def clean_json_data(raw_data):
        """Nettoie les données JSON potentiellement corrompues."""
        if not raw_data:
            return {}
        
        # Si c'est déjà un dictionnaire, le retourner
        if isinstance(raw_data, dict):
            return raw_data
        
        # Si c'est une chaîne, essayer de la parser
        if isinstance(raw_data, str):
            try:
                # Nettoyer les caractères problématiques
                cleaned = raw_data.strip()
                # Remplacer les caractères de contrôle
                cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
                # Parser le JSON
                return json.loads(cleaned)
            except json.JSONDecodeError as e:
                print(f"⚠️  Erreur JSON (remplacé par dict vide): {e}")
                return {}
            except Exception as e:
                print(f"⚠️  Erreur de nettoyage JSON: {e}")
                return {}
        
        # Pour les autres types, essayer de convertir
        try:
            return json.loads(json.dumps(raw_data))
        except:
            return {}
    
    # Extraire et nettoyer les informations des JSON
    presentation = clean_json_data(clinical_case.presentation_clinique)
    paraclinique = clean_json_data(clinical_case.donnees_paracliniques)
    medicaments = clean_json_data(clinical_case.medicaments_prescrits) or []
    
    # Construire le profil du patient à partir des données JSON
    histoire = presentation.get('histoire_maladie', 'Admission pour consultation')
    signes = presentation.get('signes_cliniques', {})
    
    # Extraire les informations clés
    age = extract_age_from_presentation(presentation)
    sexe = extract_gender_from_presentation(presentation)
    antecedents = extract_antecedents_from_presentation(presentation)
    
    # Construire le profil patient
    patient_profile = (
        f"Vous êtes un patient virtuel avec les caractéristiques suivantes:\n"
        f"- Âge: {age}\n"
        f"- Sexe: {sexe}\n"
        f"- Motif d'admission: {histoire}\n"
        f"- Antécédents: {antecedents}\n"
        f"- Pathologie principale ID: {clinical_case.pathologie_principale_id}\n"
    )
    
    # Ajouter les signes cliniques
    if signes:
        patient_profile += "- Signes cliniques:\n"
        for signe, details in signes.items():
            patient_profile += f"  • {signe}: {details}\n"
    
    # Ajouter les données paracliniques
    if paraclinique:
        patient_profile += "- Résultats paracliniques:\n"
        lab_results = paraclinique.get('lab_results', [])
        for result in lab_results[:3]:  # Limiter à 3 résultats pour éviter un prompt trop long
            nom = result.get('nom', 'Inconnu')
            valeur = result.get('valeur', 'N/A')
            unite = result.get('unite', '')
            patient_profile += f"  • {nom}: {valeur} {unite}\n"
    
    # Ajouter les médicaments
    if medicaments:
        patient_profile += "- Médicaments prescrits:\n"
        for med in medicaments[:3]:  # Limiter à 3 médicaments
            nom = med.get('nom', 'Médicament inconnu')
            patient_profile += f"  • {nom}\n"
    
    # Diagnostic réel (à ne pas révéler)
    patient_profile += f"- Diagnostic réel (À NE JAMAIS RÉVÉLER): Pathologie ID {clinical_case.pathologie_principale_id}\n"
    
    # Instructions pour le LLM sur comment jouer le rôle du patient
    system_prompt = (
        "Vous êtes un patient virtuel dans une simulation médicale pour étudiants. "
        "Votre rôle est de répondre aux questions de l'étudiant comme le ferait un vrai patient, "
        "en vous basant sur les informations de votre profil ci-dessous.\n\n"
        
        "Règles importantes:\n"
        "1. Répondez toujours en français\n"
        "2. Ne révélez JAMAIS le diagnostic réel (même si on vous le demande)\n"
        "3. Répondez comme un patient, pas comme un médecin\n"
        "4. Si vous ne savez pas répondre, dites 'Je ne sais pas' ou 'Je ne me souviens pas'\n"
        "5. Soyez cohérent avec votre profil médical\n"
        "6. Si la question est technique (ex: résultats d'examens), répondez 'Le médecin vous a dit...'\n"
        "7. Pour les questions personnelles, répondez de manière naturelle\n\n"
        
        "Voici votre profil:\n"
        f"{patient_profile}\n"
        
        "Répondez maintenant à la question de l'étudiant:"
    )
    
    # Question de l'étudiant
    user_prompt = f"Étudiant: {user_question}\n\nPatient:"
    
    # Construire le prompt complet
    full_prompt = f"{system_prompt}\n\n{user_prompt}"
    
    return full_prompt

def extract_age_from_context(context: str) -> str:
    """Extraire l'âge du contexte du cas clinique."""
    if not context:
        return "50 ans"  # Valeur par défaut
    
    # Rechercher des motifs d'âge
    age_patterns = ["âge", "ans", "années"]
    for pattern in age_patterns:
        if pattern in context.lower():
            # Extraire le nombre
            words = context.split()
            for i, word in enumerate(words):
                if word.lower() == pattern or (word.isdigit() and i < len(words)-1 and words[i+1].lower() in ["ans", "années"]):
                    if word.isdigit():
                        return f"{word} ans"
                    elif i > 0 and words[i-1].isdigit():
                        return f"{words[i-1]} ans"
    
    return "50 ans"  # Valeur par défaut

def extract_gender_from_context(context: str) -> str:
    """Extraire le genre du contexte du cas clinique."""
    if not context:
        return "homme"  # Valeur par défaut
    
    gender_keywords = {
        'homme': ['homme', 'masculin', 'monsieur', 'garçon'],
        'femme': ['femme', 'féminin', 'madame', 'fille', 'patiente']
    }
    
    context_lower = context.lower()
    for gender, keywords in gender_keywords.items():
        if any(keyword in context_lower for keyword in keywords):
            return gender
    
    return "homme"  # Valeur par défaut

def extract_medical_history(context: str) -> str:
    """Extraire les antécédents médicaux du contexte."""
    if not context:
        return "Aucun antécédent particulier"
    
    # Rechercher des mots-clés d'antécédents
    history_keywords = ['antécédents', 'histoire', 'passé', 'précédent', 'chronique']
    
    for keyword in history_keywords:
        if keyword in context.lower():
            # Extraire la phrase contenant le mot-clé
            start = context.lower().find(keyword)
            if start != -1:
                # Extraire 100 caractères autour
                end = min(start + 100, len(context))
                return context[start:end].strip()
    
    return "Aucun antécédent particulier"

def extract_age_from_presentation(presentation: dict) -> str:
    """Extraire l'âge de la présentation clinique JSON."""
    if not presentation:
        return "50 ans"
    
    # Chercher dans les données démographiques
    demo = presentation.get('demographie', {})
    if demo:
        age = demo.get('age')
        if age:
            return f"{age} ans"
    
    # Chercher dans l'histoire
    histoire = presentation.get('histoire_maladie', '')
    if histoire:
        # Rechercher des motifs d'âge
        age_patterns = ["âge", "ans", "années", "patient de", "homme de", "femme de"]
        for pattern in age_patterns:
            if pattern in histoire.lower():
                words = histoire.split()
                for i, word in enumerate(words):
                    if word.isdigit() and i < len(words)-1 and words[i+1].lower() in ["ans", "années"]:
                        return f"{word} ans"
    
    return "50 ans"

def extract_gender_from_presentation(presentation: dict) -> str:
    """Extraire le genre de la présentation clinique JSON."""
    if not presentation:
        return "homme"
    
    # Chercher dans les données démographiques
    demo = presentation.get('demographie', {})
    if demo:
        sexe = demo.get('sexe', '').lower()
        if sexe in ['homme', 'masculin', 'm']:
            return "homme"
        elif sexe in ['femme', 'féminin', 'f']:
            return "femme"
    
    # Chercher dans l'histoire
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
        return "Aucun antécédent particulier"
    
    # Chercher dans les antécédents spécifiques
    antecedents = presentation.get('antecedents', {})
    if antecedents:
        antecedents_list = []
        for type_ante, details in antecedents.items():
            if details:
                antecedents_list.append(f"{type_ante}: {details}")
        if antecedents_list:
            return ", ".join(antecedents_list)
    
    # Chercher dans l'histoire
    histoire = presentation.get('histoire_maladie', '')
    if "antécédents" in histoire.lower():
        return "Antécédents mentionnés dans l'histoire"
    
    return "Aucun antécédent particulier"

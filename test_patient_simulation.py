#!/usr/bin/env python3
"""
Test du nouveau système de simulation de patient virtuel.
"""

import requests
import json

def test_patient_simulation():
    """Teste le système de patient virtuel avec un cas clinique."""
    try:
        # Utiliser le cas clinique ID 1 (qui existe dans la base)
        url = "http://localhost:8000/api/v1/chat/1"
        
        # Question de test pour le patient
        questions = [
            "Bonjour, comment vous sentez-vous aujourd'hui ?",
            "Depuis quand avez-vous ces symptômes ?",
            "Avez-vous des antécédents médicaux ?",
            "Pouvez-vous décrire votre douleur ?",
            "Avez-vous pris des médicaments récemment ?"
        ]
        
        print("=== Test du système de patient virtuel ===")
        print(f"Cas clinique: ID 1")
        print("\n" + "="*50)
        
        for i, question in enumerate(questions, 1):
            print(f"\nQuestion {i}: {question}")
            
            payload = {
                "prompt": question
            }
            
            headers = {
                "Content-Type": "application/json"
            }
            
            try:
                response = requests.post(url, data=json.dumps(payload), headers=headers)
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"Réponse du patient: {result['response']}")
                    print(f"Diagnostic (caché): {result['diagnostic_hint']}")
                    print("-" * 40)
                else:
                    print(f"Erreur {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"Erreur lors de la requête: {e}")
                
        print("\n=== Test terminé ===")
        
    except Exception as e:
        print(f"Erreur lors du test: {e}")

if __name__ == "__main__":
    test_patient_simulation()
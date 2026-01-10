#!/usr/bin/env python3
"""
Script pour tester le système RAG.
"""

import requests
import json

def test_rag():
    """Teste le système RAG avec une question."""
    try:
        url = "http://localhost:8000/api/v1/chat/1"
        
        # Question de test
        question = "Quels sont les symptômes du patient fumeur ?"
        
        payload = {
            "prompt": question
        }
        
        headers = {
            "Content-Type": "application/json"
        }
        
        print(f"Test du système RAG avec la question: {question}")
        
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("\n=== Réponse réussie ===")
            print(f"Réponse: {result['response']}")
            print(f"Contexte utilisé: {result['context_used']}")
            print(f"Nombre de cas trouvés: {result['cases_found']}")
            print(f"Méthode de recherche: {result['search_method']}")
        else:
            print(f"\nErreur {response.status_code}: {response.text}")
            
    except Exception as e:
        print(f"Erreur lors du test: {e}")

if __name__ == "__main__":
    test_rag()
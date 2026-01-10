# Système de RAG Clinique avec DeepSeek et OpenRouter

Ce projet implémente un système de Retrieval-Augmented Generation (RAG) pour les cas cliniques utilisant le modèle DeepSeek via OpenRouter.

## Prérequis

- Docker et Docker Compose
- Python 3.8+
- Compte OpenRouter avec accès à DeepSeek

## Installation

1. **Cloner le dépôt**
```bash
git clone [URL_DU_DEPOT]
cd TEST_llm
```

2. **Créer un fichier .env**
Copiez le fichier `.env.example` en `.env` et remplissez les valeurs:
```bash
cp .env.example .env
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

## Configuration de la Base de Données

1. **Démarrer le conteneur TimescaleDB**
```bash
docker-compose -f docker/docker-compose.yml up -d
```

2. **Initialiser la base de données avec pgvector**
```bash
python init_db.py
```

3. **Peupler la base de données**
Vous pouvez utiliser le fichier `cas.sql` pour peupler la base:
```bash
psql -h localhost -p 5433 -U postgres -d postgres -f cas.sql
```

## Démarrage de l'API

```bash
uvicorn app.main:app --reload
```

L'API sera disponible à l'adresse `http://localhost:8000`

## Endpoints

- **POST /api/v1/chat/{case_id}** : Poser une question sur un cas clinique
```json
{
  "prompt": "Quels sont les symptômes principaux de ce cas?"
}
```

## Architecture

1. **Base de données** : TimescaleDB avec extension pgvector pour le stockage des embeddings
2. **Embeddings** : Modèle `text-embedding-3-small` via OpenRouter
3. **LLM** : DeepSeek Chat v3.1 via OpenRouter
4. **RAG Pipeline** : Recherche de similarité + génération augmentée

## Configuration Docker

Le fichier `docker/docker-compose.yml` configure:
- TimescaleDB avec pgvector
- Volume persistant pour les données
- Port 5433 mappé sur 5432

## Variables d'Environnement

| Variable | Description | Valeur par défaut |
|----------|-------------|------------------|
| OPENROUTER_API_KEY | Clé API OpenRouter | (requis) |
| OPENROUTER_URL | URL de l'API OpenRouter | https://openrouter.ai/api/v1 |
| MODEL_NAME | Modèle LLM à utiliser | deepseek/deepseek-chat-v3.1:free |
| DATABASE_URL | URL de la base de données | postgresql://postgres:charielle1@localhost:5433/postgres |

## Déploiement

Pour un déploiement en production:

1. Construire l'image Docker:
```bash
docker build -t clinical-rag .
```

2. Configurer les variables d'environnement dans Docker

3. Déployer avec docker-compose ou Kubernetes

## Problèmes Connus

- Assurez-vous que l'extension pgvector est bien installée dans la base de données
- Vérifiez que les embeddings sont générés avant la recherche de similarité
- Le modèle DeepSeek peut avoir des limitations de taux via OpenRouter

## Corrections Récentes

### Fix SQL Syntax Error (2024)
- **Problème** : Le script `test_new_case.py` utilisait des commentaires Python (`#`) dans les requêtes SQL, ce qui causait une erreur de syntaxe SQL.
- **Solution** : Remplacement des commentaires `#` par `--` (syntaxe SQL standard).
- **Fichier modifié** : `test_new_case.py` (ligne 24)
- **Impact** : Le test fonctionne maintenant correctement et charge les cas cliniques depuis la base de données.

## Historique des Versions

### v1.1 (Dernière version)
- Correction du bug SQL dans les tests
- Amélioration de la documentation
- Support complet pour 129 cas cliniques enrichis

### v1.0 (Version initiale)
- Implémentation initiale du système RAG
- Intégration avec TimescaleDB et pgvector
- Support de base pour les cas cliniques

## Licence

MIT
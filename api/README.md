# Déploiement — Membre 5

## Contenu
- `main.py` : API FastAPI avec /health, /predict, /metrics
- `requirements.txt` : dépendances Python
- `Dockerfile` (racine) : containerisation de l'API
- `.github/workflows/ci.yml` : pipeline CI/CD

## Endpoints
- `GET /health` : vérifie que le service est actif
- `POST /predict` : renvoie une prédiction (0=good, 1=bad) à partir des features client
- `GET /metrics` : monitoring (uptime, temps de réponse, nb prédictions, ratio bad/good)

## Modèle utilisé
Random Forest (roc_auc=0.784), exporté depuis MLflow en `ml/model.pkl`
via `ml/src/export_model.py` (contournement d'un bug MLflow Registry
sur Windows/SQLite empêchant le chargement direct par alias).

## Lancer en local
```powershell
uvicorn api.main:app --reload
```

## Lancer avec Docker
```powershell
docker build -t karar-credit-api .
docker run -d -p 8000:8000 --name karar-api karar-credit-api
```

## CI/CD
À chaque push sur `main` : installation des dépendances, vérification
de l'import de l'API, build de l'image Docker, test du endpoint /health
dans le conteneur.
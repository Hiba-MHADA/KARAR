# Ingestion — Membre 1

## Source des données
Dataset "German Credit Data" (Kaggle)
https://www.kaggle.com/datasets/uciml/german-credit

## Pipeline
1. `split_data.py` : sépare le CSV source en `clients.csv` (infos démographiques) 
   et `credit_history.csv` (infos financières), reliés par `client_id`.
2. `pipelines/load_credit_data.py` : pipeline dlt qui charge les 2 CSV dans DuckDB.

## Comment relancer
```powershell
python ingestion/split_data.py
python ingestion/pipelines/load_credit_data.py
```

## Résultat
Fichier DuckDB : `karar_credit_scoring.duckdb`
Dataset : `raw`

Tables créées :
- `raw_clients` (1000 lignes) : client_id, Age, Sex, Job, Housing
- `raw_credit_history` (1000 lignes) : client_id, Saving accounts, 
  Checking account, Credit amount, Duration, Purpose

## ⚠️ Note pour Membre 4 (ML)
Ce dataset n'a pas de colonne cible (pas de label "risque/défaut").
Il faudra soit trouver une version du dataset avec le label, soit 
définir une règle métier pour créer une variable cible.
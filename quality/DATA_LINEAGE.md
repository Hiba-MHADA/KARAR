# Data Lineage - Projet KARAR (Credit Scoring)

## Vue d'ensemble

```mermaid
graph LR
    A[German Credit Data - Kaggle/UCI] -->|split_data.py| B[clients.csv]
    A -->|split_data.py| C[credit_history.csv]
    B -->|pipeline dlt - M1| D[(raw.raw_clients)]
    C -->|pipeline dlt - M1| E[(raw.raw_credit_history)]
    D -->|dbt: stg_clients.sql - M2| F[(main.stg_clients)]
    E -->|dbt: stg_credit_history.sql - M2| G[(main.stg_credit_history)]
    F -->|LEFT JOIN - M2| H[(main.mart_credit_scoring)]
    G -->|LEFT JOIN| H
    H -->|certifie par M3| I[Membre 4 - Machine Learning]
```

## Detail par couche

| Couche | Objet | Type | Responsable | Role |
|---|---|---|---|---|
| Source | German Credit Data (Kaggle) | fichier CSV brut | M1 | Source externe |
| Extraction | clients.csv, credit_history.csv | CSV | M1 (split_data.py) | Decoupage du CSV source en 2 fichiers relies par client_id |
| Ingestion | raw.raw_clients, raw.raw_credit_history | table DuckDB (dlt) | M1 | Chargement brut sans transformation |
| Staging | main.stg_clients, main.stg_credit_history | vue dbt | M2 | Nettoyage : renommage, mapping job_code, NULL -> none |
| Mart | main.mart_credit_scoring | table dbt | M2 (build) / M3 (certification) | Table finale, 1 ligne par client, sous contrat de donnees |
| Consommation | Modele de scoring | - | M4 | Consomme exclusivement mart_credit_scoring |

## Regle de gouvernance

Les couches en aval (M3, M4) ne doivent lire que main.mart_credit_scoring, jamais directement les tables raw.* ou les vues stg_*.

## Lineage interactif (DAG dbt)

```bash
cd transformation/karar_credit_scoring
dbt docs generate
dbt docs serve --port 8081
```

Ceci ouvre une UI navigable dans le navigateur avec le DAG complet, la doc de chaque colonne, et les tests associes.

# Orchestration — Dagster

## Pipeline
4 assets orchestrés dans l'ordre :
1. `ingestion_data` : execute le pipeline dlt (split + chargement DuckDB)
2. `dbt_transformation` : execute `dbt run` (staging -> marts)
3. `dbt_tests` : execute `dbt test` (55 tests qualite)
4. `ml_training` : reentraine et exporte le modele ML en .pkl

## Prerequis
- Package `dbt-duckdb` installe
- Fichier `~/.dbt/profiles.yml` configure avec le profil `karar_credit_scoring`
  pointant vers `karar_credit_scoring.duckdb` a la racine du projet

## Lancer
```powershell
dagster dev -f orchestration/definitions.py
```
Puis ouvrir http://127.0.0.1:3000, aller dans Assets, cocher les 4 assets,
cliquer "Materialize selected".

## Dernier run
Pipeline complet execute avec succes en ~3min24s (ingestion -> dbt -> tests -> ML).
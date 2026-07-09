# Transformation — Membre 2 (dbt)

## Objectif
Transformer les tables brutes de M1 (dlt/DuckDB) en une table analytique
finale prête pour la certification qualité (M3) et le Machine Learning (M4).

## Stack
dbt-core 1.11.12, dbt-duckdb 1.8.4, Python 3.11.9

## Structure
transformation/karar_credit_scoring/
├── models/
│   ├── staging/
│   │   ├── _staging__sources.yml   → déclaration des sources brutes
│   │   ├── _staging__models.yml    → doc + tests staging
│   │   ├── stg_clients.sql
│   │   └── stg_credit_history.sql
│   └── marts/
│       ├── _marts__models.yml      → doc + tests mart
│       └── mart_credit_scoring.sql

## Comment relancer le pipeline
cd transformation/karar_credit_scoring
dbt debug          # vérifie la connexion DuckDB
dbt run            # exécute staging + mart
dbt test           # lance les tests qualité
dbt docs generate  # génère la documentation
dbt docs serve --port 8081   # ouvre le lineage graph dans le navigateur

## Résultat final
Table : main.mart_credit_scoring
Grain : 1 ligne = 1 client (client_id unique, 1000 lignes)

## Colonnes du mart
| Colonne | Description |
|---|---|
| client_id | Identifiant unique du client |
| age, age_bracket | Âge et tranche d'âge |
| sex | Sexe (male/female) |
| job_code, job_level | Code emploi et libellé (unskilled_non_resident → highly_skilled) |
| housing | Type de logement (own/rent/free) |
| saving_accounts, checking_account | Comptes épargne/courant (NULL converti en 'none') |
| credit_amount, duration, purpose | Détails du crédit demandé |
| amount_per_month | Feature dérivée : credit_amount / duration |

## Choix de modélisation justifiés
- Staging = vues (léger, recalculé à chaque run), Marts = table (matérialisée
  pour les couches en aval M3/M4).
- LEFT JOIN entre clients et credit_history pour ne perdre aucun client
  même en cas d'anomalie côté historique de crédit.
- NULL dans saving_accounts/checking_account traités comme "aucun compte"
  (valeur métier), pas comme donnée manquante à imputer.

## ⚠️ Point ouvert pour l'équipe
Le dataset German Credit n'a pas de colonne cible (label risque/défaut).
Deux options à trancher collectivement avant que M4 puisse entraîner un modèle :
1. Trouver une version du dataset avec le label "risk" (bon/mauvais client)
2. Définir une règle métier proxy (à documenter comme hypothèse assumée
   dans le Data Contract de M3)
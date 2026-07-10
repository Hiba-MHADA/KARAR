# Data Contract - main.mart_credit_scoring

| | |
|---|---|
| **Contrat** | v1.0.0 |
| **Table** | `main.mart_credit_scoring` (DuckDB, fichier `karar_credit_scoring.duckdb`) |
| **Proprietaire (owner)** | Membre 3 - Qualite des donnees, pour le compte de l'equipe KARAR |
| **Producteur** | Membre 2 - Transformation (dbt), sur la base des tables brutes de Membre 1 (dlt) |
| **Consommateur(s)** | Membre 4 - Machine Learning ; toute analyse en aval du projet |
| **Statut** | Certifie - voir QUALITY_CERTIFICATION_REPORT.md |
| **Enforcement technique** | `contract: {enforced: true}` dans `transformation/karar_credit_scoring/models/marts/_marts__models.yml` - le build dbt echoue si un type de colonne change sans mise a jour du contrat |

## 1. Grain

1 ligne = 1 client. `client_id` est unique et non-null sur les 1000 lignes.

## 2. Schema garanti

| Colonne | Type | Nullable | Contrainte / valeurs autorisees |
|---|---|---|---|
| client_id | BIGINT | non | unique |
| age | BIGINT | non | 18-100 |
| age_bracket | VARCHAR | non | <25, 25-40, 41-60, 60+ |
| sex | VARCHAR | non | male, female |
| job_code | BIGINT | non | 0-3 |
| job_level | VARCHAR | non | unskilled_non_resident, unskilled_resident, skilled, highly_skilled |
| housing | VARCHAR | non | own, rent, free |
| saving_accounts | VARCHAR | non | none, little, moderate, quite rich, rich |
| checking_account | VARCHAR | non | none, little, moderate, rich |
| credit_amount | BIGINT | non | > 0 |
| duration | BIGINT | non | 1-120 (mois) |
| purpose | VARCHAR | non | business, car, domestic appliances, education, furniture/equipment, radio/TV, repairs, vacation/others |
| amount_per_month | DOUBLE | non | > 0, derivee = credit_amount / duration |

Ce schema est applique techniquement (dbt model contract) : toute modification de nom ou de type de colonne cote transformation/ fait echouer dbt run tant que ce document et le fichier .yml associe n'ont pas ete mis a jour en consequence.

## 3. Regles metier / hypotheses assumees

- **none est une valeur metier, pas une donnee manquante.** Les comptes epargne/courant absents dans la source (NULL) sont convertis en 'none' explicite des le staging.
- **Aucun client n'est perdu.** La jointure stg_clients LEFT JOIN stg_credit_history garantit que les 1000 clients sont tous presents dans le mart, meme en cas d'anomalie cote historique de credit. Verifie par assert_row_count_matches_source.
- **amount_per_month est une feature derivee**, recalculee a chaque run. Sa coherence est verifiee par assert_amount_per_month_is_consistent.

## 4. Limitation connue (dette assumee, pas un defaut de qualite)

Ce dataset ne contient pas de colonne cible (label de risque/defaut). Ce n'est pas un defaut de qualite du mart - les 13 colonnes livrees sont 100% completes et valides - mais une limitation intrinseque du dataset source qui bloque Membre 4 pour l'entrainement d'un modele.

Deux options a trancher collectivement :
1. Rechercher une version du dataset avec le label risk (bon/mauvais client).
2. Definir une regle metier proxy et la documenter comme hypothese assumee (v1.1.0).

## 5. Politique de changement

- Ajout d'une colonne nullable -> mineur.
- Renommage, suppression ou changement de type -> majeur, necessite mise a jour de ce document + du yml + notification a Membre 4.
- Toute PR touchant mart_credit_scoring.sql doit repasser dbt test (55/55) avant review.

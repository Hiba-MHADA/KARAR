# KARAR — Membre 4 : Machine Learning

Prend `main.mart_credit_scoring` (certifiée par Membre 3) et livre un modèle
de scoring de risque crédit versionné et évalué dans MLflow.

## ⚠️ Point bloquant résolu : label manquant

Le mart n'a pas de colonne cible. Solution retenue : le dataset Kaggle sans
label et le dataset UCI Statlog "German Credit Data" original sont la même
source — Kaggle a simplement supprimé la colonne cible en le republiant.

Un miroir du dataset UCI original avec le label a été utilisé :
`https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/master/credit.csv`
(colonne `default` : 1 = bon client, 2 = mauvais client).

**Validation faite** : alignement vérifié ligne à ligne (age, credit_amount,
duration) entre ce fichier et `mart_credit_scoring` trié par `client_id` —
1000/1000 lignes identiques, 0 écart. Répartition obtenue (700 bons / 300
mauvais) conforme à la répartition connue et documentée du dataset Statlog.

⚠️ À valider en sync d'équipe : la méthode est vérifiée techniquement, mais
c'est une source externe au Kaggle initial, donc à entériner ensemble avant
la mise en prod finale.

## Installation

```bash
pip install -r requirements.txt
```

## Pipeline

```bash
python scripts_setup_target.py     # génère data/credit_target.csv (déjà fait, gardé pour traçabilité)
python src/data_prep.py            # jointure mart + label, split train/test
python src/train.py                # entraîne, évalue, logue et enregistre dans MLflow
mlflow ui --backend-store-uri sqlite:///mlflow.db   # explorer les runs et le registry
```

## Méthodologie

- **Préparation** : jointure `mart_credit_scoring` + label sur `client_id`,
  split stratifié 80/20 (conserve le ratio 70% bons / 30% mauvais clients).
- **Feature engineering** : `age_bracket` et `job_code` écartés (doublons de
  `age` et `job_level` déjà présents dans le mart). Variables catégorielles
  en one-hot, variables numériques standardisées, le tout dans un
  `sklearn.Pipeline` unique (le préprocesseur est fit uniquement sur le train,
  pas de fuite de données).
- **Modèles candidats** : régression logistique, random forest, gradient
  boosting, avec `class_weight="balanced"` où possible vu le déséquilibre 70/30.
- **Évaluation** : accuracy, precision, recall, f1, ROC-AUC + matrice de
  confusion, sur un test set jamais vu à l'entraînement.
- **MLflow tracking** : chaque run logue params, métriques, matrice de
  confusion et le modèle complet.
- **MLflow Model Registry** : le meilleur modèle (par ROC-AUC) est enregistré
  sous `karar_credit_scoring_model` avec l'alias `champion`.

## Résultats

| Modèle | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| **random_forest (champion)** | 0.715 | 0.519 | 0.667 | 0.584 | **0.784** |
| logistic_regression | 0.715 | 0.518 | 0.733 | 0.607 | 0.745 |
| gradient_boosting | 0.755 | 0.622 | 0.467 | 0.533 | 0.744 |

Le random forest est retenu comme champion pour son ROC-AUC (meilleure
séparation des classes bons/mauvais clients dans l'absolu). À noter pour la
sync d'équipe :
- Le gradient boosting a la meilleure accuracy et precision, mais un recall
  bien plus faible (0.467) — il rate presque 1 mauvais client sur 2.
- La régression logistique a le meilleur recall (0.733) sur les mauvais
  clients, la classe la plus coûteuse à rater dans un contexte crédit.

Le choix du ROC-AUC comme critère de sélection est discutable ici : si
l'équipe/le métier préfère minimiser le risque de valider un mauvais client
(prioriser le recall plutôt que le ROC-AUC), la régression logistique serait
un meilleur candidat pour la mise en prod. Point à trancher ensemble.

## Pour Membre 5 (Déploiement)

```python
import mlflow
mlflow.set_tracking_uri("sqlite:///mlflow.db")
model = mlflow.pyfunc.load_model("models:/karar_credit_scoring_model@champion")
model.predict(df)  # df avec les colonnes NUMERIC_FEATURES + CATEGORICAL_FEATURES de src/train.py
```

Le fichier `mlflow.db` doit être committé/monté pour que l'API FastAPI
puisse charger ce modèle par son alias.
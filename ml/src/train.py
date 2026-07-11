import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

EXPERIMENT_NAME = "karar_credit_scoring"
MODEL_NAME = "karar_credit_scoring_model"

NUMERIC_FEATURES = ["age", "credit_amount", "duration", "amount_per_month"]
CATEGORICAL_FEATURES = ["sex", "job_level", "housing", "saving_accounts", "checking_account", "purpose"]

MODELS = {
    "logistic_regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
    "random_forest": RandomForestClassifier(n_estimators=300, max_depth=8, class_weight="balanced", random_state=42),
    "gradient_boosting": GradientBoostingClassifier(n_estimators=200, max_depth=3, random_state=42),
}


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )


def evaluate(model, X_test, y_test) -> dict:
    preds = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    return {
        "accuracy": accuracy_score(y_test, preds),
        "precision": precision_score(y_test, preds),
        "recall": recall_score(y_test, preds),
        "f1": f1_score(y_test, preds),
        "roc_auc": roc_auc_score(y_test, proba),
    }, preds


def main():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment(EXPERIMENT_NAME)

    train_df = pd.read_csv("data/train.csv")
    test_df = pd.read_csv("data/test.csv")

    X_train, y_train = train_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES], train_df["target"]
    X_test, y_test = test_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES], test_df["target"]

    results = []

    for model_name, estimator in MODELS.items():
        with mlflow.start_run(run_name=model_name) as run:
            pipeline = Pipeline([
                ("preprocessor", build_preprocessor()),
                ("classifier", estimator),
            ])
            pipeline.fit(X_train, y_train)

            metrics, preds = evaluate(pipeline, X_test, y_test)

            mlflow.log_param("model_type", model_name)
            mlflow.log_metrics(metrics)

            fig = ConfusionMatrixDisplay.from_predictions(y_test, preds, display_labels=["good", "bad"]).figure_
            mlflow.log_figure(fig, "confusion_matrix.png")

            mlflow.sklearn.log_model(pipeline, artifact_path="model", input_example=X_train.head(3))

            results.append({"run_id": run.info.run_id, "model_name": model_name, **metrics})
            print(f"[{model_name}] " + " | ".join(f"{k}={v:.3f}" for k, v in metrics.items()))

    results_df = pd.DataFrame(results).sort_values("roc_auc", ascending=False)
    results_df.to_csv("results_summary.csv", index=False)
    print("\nClassement (par roc_auc):")
    print(results_df.to_string(index=False))

    best = results_df.iloc[0]
    print(f"\nMeilleur modèle : {best['model_name']} (run_id={best['run_id']})")
    register_best_model(best["run_id"], best["model_name"])


def register_best_model(run_id: str, model_name: str):
    client = MlflowClient()
    model_uri = f"runs:/{run_id}/model"
    mv = mlflow.register_model(model_uri, MODEL_NAME)
    client.set_registered_model_alias(MODEL_NAME, "champion", mv.version)
    client.set_model_version_tag(MODEL_NAME, mv.version, "source_model", model_name)
    print(f"Modèle enregistré : {MODEL_NAME} v{mv.version} -> alias 'champion'")


if __name__ == "__main__":
    main()
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC_FEATURES = ["age", "credit_amount", "duration", "amount_per_month"]
CATEGORICAL_FEATURES = ["sex", "job_level", "housing", "saving_accounts", "checking_account", "purpose"]

train_df = pd.read_csv("data/train.csv")
X_train, y_train = train_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES], train_df["target"]

preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), NUMERIC_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
    ]
)

pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(n_estimators=300, max_depth=8, class_weight="balanced", random_state=42)),
])

pipeline.fit(X_train, y_train)
joblib.dump(pipeline, "model.pkl")
print("Modele exporte : ml/model.pkl")
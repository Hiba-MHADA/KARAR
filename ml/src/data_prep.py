import duckdb
import pandas as pd
from sklearn.model_selection import train_test_split

DUCKDB_PATH = "data/karar_credit_scoring.duckdb"
TARGET_PATH = "data/credit_target.csv"

# On écarte age_bracket et job_code : ce sont des doublons dérivés
# de age et job_level, donc redondants pour un modèle.
FEATURE_COLUMNS = [
    "age",
    "sex",
    "job_level",
    "housing",
    "saving_accounts",
    "checking_account",
    "credit_amount",
    "duration",
    "purpose",
    "amount_per_month",
]


def load_mart() -> pd.DataFrame:
    con = duckdb.connect(DUCKDB_PATH, read_only=True)
    df = con.execute("SELECT * FROM main.mart_credit_scoring ORDER BY client_id").fetchdf()
    con.close()
    return df


def load_target() -> pd.DataFrame:
    return pd.read_csv(TARGET_PATH)


def build_dataset() -> pd.DataFrame:
    mart = load_mart()
    target = load_target()

    df = mart.merge(target, on="client_id", how="inner", validate="one_to_one")
    assert len(df) == len(mart) == 1000, "Jointure incomplète — vérifier l'alignement des client_id"

    return df[["client_id"] + FEATURE_COLUMNS + ["target", "risk_label"]]


def main():
    df = build_dataset()

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        random_state=42,
        stratify=df["target"],
    )

    train_df.to_csv("data/train.csv", index=False)
    test_df.to_csv("data/test.csv", index=False)

    print(f"Dataset complet : {len(df)} clients")
    print(f"Train : {len(train_df)} | Test : {len(test_df)}")
    print("Répartition target (train) :")
    print(train_df["risk_label"].value_counts(normalize=True).round(3))


if __name__ == "__main__":
    main()
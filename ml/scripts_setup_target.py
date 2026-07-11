import pandas as pd

SOURCE_URL = "https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/master/credit.csv"

def main():
    uci = pd.read_csv(SOURCE_URL)
    target = pd.DataFrame({
        "client_id": range(len(uci)),
        "risk_label": uci["default"].map({1: "good", 2: "bad"}),
        "target": uci["default"].map({1: 0, 2: 1}),  # 1 = mauvais client
    })
    target.to_csv("data/credit_target.csv", index=False)
    print(target["risk_label"].value_counts())
    print("Fichier data/credit_target.csv créé")

if __name__ == "__main__":
    main()
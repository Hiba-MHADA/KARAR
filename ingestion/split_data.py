import pandas as pd

df = pd.read_csv("ingestion/data_raw/credit_data.csv")
df = df.rename(columns={"Unnamed: 0": "client_id"})

clients = df[["client_id", "Age", "Sex", "Job", "Housing"]]
credit_history = df[["client_id", "Saving accounts", "Checking account",
                      "Credit amount", "Duration", "Purpose"]]

clients.to_csv("ingestion/data_raw/clients.csv", index=False)
credit_history.to_csv("ingestion/data_raw/credit_history.csv", index=False)

print("clients.csv:", clients.shape)
print("credit_history.csv:", credit_history.shape)
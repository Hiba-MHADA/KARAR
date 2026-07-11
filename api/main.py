import mlflow
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

MLFLOW_TRACKING_URI = "sqlite:///ml/mlflow.db"
MODEL_URI = "models:/karar_credit_scoring_model@champion"

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
model = mlflow.pyfunc.load_model(MODEL_URI)

app = FastAPI(title="KARAR Credit Scoring API")


class CreditRequest(BaseModel):
    age: int
    credit_amount: int
    duration: int
    amount_per_month: float
    sex: str
    job_level: str
    housing: str
    saving_accounts: str
    checking_account: str
    purpose: str

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: CreditRequest):
    input_df = pd.DataFrame([request.model_dump()])
    prediction = model.predict(input_df)
    result = int(prediction[0])
    label = "bad" if result == 1 else "good"
    return {"prediction": result, "label": label}
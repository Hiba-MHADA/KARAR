import time
from datetime import datetime, timezone

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel

model = joblib.load("ml/model.pkl")

app = FastAPI(title="KARAR Credit Scoring API")

START_TIME = time.time()
METRICS = {
    "total_requests": 0,
    "total_predictions": 0,
    "predictions_good": 0,
    "predictions_bad": 0,
    "total_response_time": 0.0,
    "last_prediction_at": None,
}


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


@app.middleware("http")
async def track_requests(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    METRICS["total_requests"] += 1
    METRICS["total_response_time"] += duration
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    uptime_seconds = time.time() - START_TIME
    avg_response_time = (
        METRICS["total_response_time"] / METRICS["total_requests"]
        if METRICS["total_requests"] > 0
        else 0
    )
    bad_ratio = (
        METRICS["predictions_bad"] / METRICS["total_predictions"]
        if METRICS["total_predictions"] > 0
        else 0
    )
    return {
        "uptime_seconds": round(uptime_seconds, 2),
        "total_requests": METRICS["total_requests"],
        "avg_response_time_ms": round(avg_response_time * 1000, 2),
        "total_predictions": METRICS["total_predictions"],
        "predictions_good": METRICS["predictions_good"],
        "predictions_bad": METRICS["predictions_bad"],
        "bad_prediction_ratio": round(bad_ratio, 3),
        "last_prediction_at": METRICS["last_prediction_at"],
    }


@app.post("/predict")
def predict(request: CreditRequest):
    input_df = pd.DataFrame([request.model_dump()])
    prediction = model.predict(input_df)
    result = int(prediction[0])
    label = "bad" if result == 1 else "good"

    METRICS["total_predictions"] += 1
    METRICS["last_prediction_at"] = datetime.now(timezone.utc).isoformat()
    if label == "bad":
        METRICS["predictions_bad"] += 1
    else:
        METRICS["predictions_good"] += 1

    return {"prediction": result, "label": label}
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator
from app.schemas import TransactionRequest

app = FastAPI(title="Real-Time Fraud Detection API", version="1.0.0")

# Expose /metrics endpoint for Prometheus
Instrumentator().instrument(app).expose(app)

# Load trained Random Forest model
MODEL_PATH = "model/fraud_model.pkl"
try:
    model = joblib.load(MODEL_PATH)
except Exception as e:
    model = None
    print(f"Warning: Could not load model from {MODEL_PATH}: {e}")

@app.get("/health")
def health_check():
    return {"status": "healthy", "model_loaded": model is not None}

@app.post("/predict")
def predict_fraud(transaction: TransactionRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")

    feature_order = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]
    data_dict = transaction.model_dump()
    df = pd.DataFrame([data_dict])[feature_order]

    prediction = int(model.predict(df)[0])
    fraud_prob = float(model.predict_proba(df)[0][1])

    result = "Fraudulent" if prediction == 1 else "Legitimate"

    return {
        "prediction": result,
        "is_fraud": bool(prediction),
        "fraud_probability": round(fraud_prob, 4)
    }

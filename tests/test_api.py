from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_predict_endpoint():
    sample_transaction = {
        "Time": 120.0,
        **{f"V{i}": 0.1 * i for i in range(1, 29)},
        "Amount": 250.50
    }
    response = client.post("/predict", json=sample_transaction)
    assert response.status_code == 200
    data = response.json()
    assert data["prediction"] in ["Fraudulent", "Legitimate"]
    assert "fraud_probability" in data

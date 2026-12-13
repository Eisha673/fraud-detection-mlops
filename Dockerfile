FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir --default-timeout=300 \
    fastapi \
    uvicorn \
    scikit-learn \
    pandas \
    joblib \
    pydantic \
    prometheus-fastapi-instrumentator

COPY ./app ./app
COPY ./model/fraud_model.pkl ./model/fraud_model.pkl

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

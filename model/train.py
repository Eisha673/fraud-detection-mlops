import os
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score

# 1. Generate Synthetic Fraud Dataset (30 features: Time, Amount, V1-V28)
feature_names = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]
X, y = make_classification(
    n_samples=5000,
    n_features=30,
    n_informative=15,
    n_redundant=5,
    weights=[0.95, 0.05],
    random_state=42
)

df = pd.DataFrame(X, columns=feature_names)
df["Amount"] = df["Amount"].abs() * 100

X_train, X_test, y_train, y_test = train_test_split(
    df, y, test_size=0.2, random_state=42, stratify=y
)

# 2. Configure MLflow Experiment
mlflow.set_experiment("Fraud_Detection_Experiment")

with mlflow.start_run(run_name="RandomForest_Baseline"):
    n_estimators = 100
    max_depth = 10

    # Train Random Forest Model
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        class_weight="balanced",
        random_state=42
    )
    model.fit(X_train, y_train)

    # Evaluate Model
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_prob)

    # Log Parameters & Metrics to MLflow
    mlflow.log_param("n_estimators", n_estimators)
    mlflow.log_param("max_depth", max_depth)
    mlflow.log_metric("accuracy", acc)
    mlflow.log_metric("f1_score", f1)
    mlflow.log_metric("roc_auc", roc_auc)

    # Register Model in MLflow Model Registry (with skops_trusted_types for MLflow 3+)
    mlflow.sklearn.log_model(
        sk_model=model,
        name="random_forest_model",
        registered_model_name="FraudDetectionRFModel",
        skops_trusted_types=["sklearn.tree._tree.Tree"]
    )

    # Save local copy for Docker container
    os.makedirs("model", exist_ok=True)
    joblib.dump(model, "model/fraud_model.pkl")

    print(f"Training Complete! Accuracy: {acc:.4f} | F1-Score: {f1:.4f} | ROC-AUC: {roc_auc:.4f}")
    print("Model saved to model/fraud_model.pkl and registered in MLflow as 'FraudDetectionRFModel'.")

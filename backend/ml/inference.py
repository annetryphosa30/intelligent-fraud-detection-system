import json, os
from pathlib import Path
import joblib
import pandas as pd
from ml.features import engineer_features
from app.services.risk import risk_from_probability

class FraudPredictor:
    def __init__(self, model_path: str, metadata_path: str):
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self.pipeline = None
        self.metadata = {}
        self.load()
    def load(self):
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found at {self.model_path}. Run python -m ml.train first.")
        self.pipeline = joblib.load(self.model_path)
        if self.metadata_path.exists():
            self.metadata = json.loads(self.metadata_path.read_text())
    def predict(self, payload: dict):
        df = pd.DataFrame([payload])
        x = engineer_features(df)
        probability = float(self.pipeline.predict_proba(x)[0,1])
        score, level, label = risk_from_probability(probability)
        factors = self.explain(payload, x)
        return probability, score, level, label, factors
    def explain(self, payload, x):
        factors = []
        avg = max(float(payload["average_transaction_amount"]), 1.0)
        if payload["amount"] / avg >= 3: factors.append("Transaction amount is unusually high versus the historical average")
        if payload["distance_from_usual_location"] >= 100: factors.append("Transaction location is far from the usual location")
        if payload["is_international"]: factors.append("International transaction")
        if payload["transaction_hour"] in [0,1,2,3,4,5,23]: factors.append("Transaction occurred at an unusual hour")
        if payload["failed_transaction_count"] / max(payload["previous_transaction_count"], 1) >= 0.15: factors.append("Elevated failed-transaction ratio")
        if payload["transaction_frequency"] >= 10: factors.append("Unusually high transaction frequency")
        if not factors: factors.append("No major rule-based risk indicators were detected")
        return factors[:5]

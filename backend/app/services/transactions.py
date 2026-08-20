import json, uuid
from sqlalchemy.orm import Session
from app.models import Transaction, Prediction, ModelVersion
from app.schemas.transaction import TransactionCreate
from ml.inference import FraudPredictor

class TransactionService:
    def __init__(self, predictor: FraudPredictor): self.predictor=predictor
    def create_and_predict(self, db: Session, user_id: int, data: TransactionCreate):
        payload=data.model_dump()
        probability, score, level, label, factors=self.predictor.predict(payload)
        tx=Transaction(transaction_id=f"TX-{uuid.uuid4().hex[:12].upper()}",user_id=user_id,**payload)
        db.add(tx); db.flush()
        mv=db.query(ModelVersion).filter_by(version="xgb-v1").first()
        if not mv:
            mv=ModelVersion(version="xgb-v1",algorithm="XGBoost",metrics_json=json.dumps(self.predictor.metadata.get("production",{})))
            db.add(mv); db.flush()
        pred=Prediction(transaction_id=tx.id,model_version_id=mv.id,fraud_probability=probability,risk_score=score,risk_level=level,prediction=label,contributing_factors_json=json.dumps(factors))
        db.add(pred); db.commit(); db.refresh(tx)
        return tx

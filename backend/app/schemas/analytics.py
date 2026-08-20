from pydantic import BaseModel
class Overview(BaseModel):
    total_transactions: int
    fraudulent_transactions: int
    suspicious_transactions: int
    fraud_rate: float
    average_risk_score: float
    high_risk_transactions: int

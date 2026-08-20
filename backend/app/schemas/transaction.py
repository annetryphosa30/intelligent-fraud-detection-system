from datetime import datetime
from pydantic import BaseModel, Field
class TransactionCreate(BaseModel):
    amount: float = Field(gt=0, le=10_000_000)
    transaction_type: str = Field(min_length=2, max_length=40)
    merchant_category: str = Field(min_length=2, max_length=80)
    location: str = Field(min_length=2, max_length=120)
    device_type: str = Field(min_length=2, max_length=40)
    payment_method: str = Field(min_length=2, max_length=40)
    transaction_hour: int = Field(ge=0, le=23)
    account_age_days: int = Field(ge=0, le=10000)
    previous_transaction_count: int = Field(ge=0, le=1_000_000)
    average_transaction_amount: float = Field(gt=0, le=10_000_000)
    failed_transaction_count: int = Field(ge=0, le=1_000_000)
    distance_from_usual_location: float = Field(ge=0, le=50000)
    is_international: bool = False
    transaction_frequency: float = Field(ge=0, le=100000)
class PredictionResponse(BaseModel):
    id: int
    transaction_id: str
    fraud_probability: float
    risk_score: float
    risk_level: str
    prediction: str
    contributing_factors: list[str]
    created_at: datetime
class TransactionResponse(BaseModel):
    transaction_id: str
    amount: float
    transaction_type: str
    merchant_category: str
    location: str
    device_type: str
    payment_method: str
    transaction_hour: int
    account_age_days: int
    previous_transaction_count: int
    average_transaction_amount: float
    failed_transaction_count: int
    distance_from_usual_location: float
    is_international: bool
    transaction_frequency: float
    timestamp: datetime
    prediction: PredictionResponse | None = None

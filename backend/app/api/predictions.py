from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Prediction, Transaction, User
from app.schemas.transaction import TransactionCreate
from app.services.transactions import TransactionService
from app.main import predictor
import json
router=APIRouter(prefix="/api/predictions",tags=["predictions"])
service=TransactionService(predictor)
@router.post("/predict",status_code=201)
def predict(data:TransactionCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    tx=service.create_and_predict(db,user.id,data); p=tx.prediction
    return {"transaction_id":tx.transaction_id,"fraud_probability":p.fraud_probability,"risk_score":p.risk_score,"risk_level":p.risk_level,"prediction":p.prediction,"contributing_factors":json.loads(p.contributing_factors_json)}
@router.get("/{prediction_id}")
def detail(prediction_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    p=db.query(Prediction).join(Transaction).filter(Prediction.id==prediction_id,Transaction.user_id==user.id).first()
    if not p: raise HTTPException(404,"Prediction not found")
    return {"id":p.id,"transaction_id":p.transaction.transaction_id,"fraud_probability":p.fraud_probability,"risk_score":p.risk_score,"risk_level":p.risk_level,"prediction":p.prediction,"contributing_factors":json.loads(p.contributing_factors_json),"created_at":p.created_at}

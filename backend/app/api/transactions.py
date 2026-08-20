from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Transaction, User
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services.transactions import TransactionService
from app.main import predictor
router=APIRouter(prefix="/api/transactions",tags=["transactions"])
service=TransactionService(predictor)
def to_response(tx):
    p=tx.prediction
    return {**{k:getattr(tx,k) for k in ["transaction_id","amount","transaction_type","merchant_category","location","device_type","payment_method","transaction_hour","account_age_days","previous_transaction_count","average_transaction_amount","failed_transaction_count","distance_from_usual_location","is_international","transaction_frequency","timestamp"]},"prediction":None if not p else {"id":p.id,"transaction_id":tx.transaction_id,"fraud_probability":p.fraud_probability,"risk_score":p.risk_score,"risk_level":p.risk_level,"prediction":p.prediction,"contributing_factors":__import__('json').loads(p.contributing_factors_json),"created_at":p.created_at}}
@router.post("",response_model=TransactionResponse,status_code=201)
def create(data:TransactionCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return to_response(service.create_and_predict(db,user.id,data))
@router.get("",response_model=list[TransactionResponse])
def history(limit:int=50,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    limit=max(1,min(limit,100)); rows=db.query(Transaction).options(joinedload(Transaction.prediction)).filter_by(user_id=user.id).order_by(Transaction.timestamp.desc()).limit(limit).all(); return [to_response(x) for x in rows]
@router.get("/{transaction_id}",response_model=TransactionResponse)
def detail(transaction_id:str,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    tx=db.query(Transaction).options(joinedload(Transaction.prediction)).filter_by(transaction_id=transaction_id,user_id=user.id).first()
    if not tx: raise HTTPException(404,"Transaction not found")
    return to_response(tx)

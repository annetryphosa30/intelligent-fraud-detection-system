from datetime import datetime, timedelta, timezone
from sqlalchemy import case, func
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Prediction, Transaction, User
router=APIRouter(prefix="/api/analytics",tags=["analytics"])
@router.get("/overview")
def overview(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    q=db.query(Prediction).join(Transaction).filter(Transaction.user_id==user.id)
    total=q.count(); fraud=q.filter(Prediction.prediction=="Potential Fraud").count(); suspicious=q.filter(Prediction.prediction=="Suspicious").count(); high=q.filter(Prediction.risk_level.in_(["HIGH","CRITICAL"])).count(); avg=q.with_entities(func.coalesce(func.avg(Prediction.risk_score),0)).scalar() or 0
    return {"total_transactions":total,"fraudulent_transactions":fraud,"suspicious_transactions":suspicious,"fraud_rate":round(fraud/total*100,2) if total else 0,"average_risk_score":round(float(avg),2),"high_risk_transactions":high}
@router.get("/fraud-trends")
def trends(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    since=datetime.now(timezone.utc)-timedelta(days=30)
    rows=db.query(func.date(Transaction.timestamp).label("date"),func.count(Transaction.id).label("total"),func.sum(case((Prediction.prediction=="Potential Fraud",1),else_=0)).label("fraud")).join(Prediction).filter(Transaction.user_id==user.id,Transaction.timestamp>=since).group_by(func.date(Transaction.timestamp)).order_by(func.date(Transaction.timestamp)).all()
    return [{"date":str(r.date),"total":r.total,"fraud":int(r.fraud or 0)} for r in rows]
@router.get("/risk-distribution")
def risk(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    rows=db.query(Prediction.risk_level,func.count(Prediction.id)).join(Transaction).filter(Transaction.user_id==user.id).group_by(Prediction.risk_level).all(); return [{"risk_level":r[0],"count":r[1]} for r in rows]
@router.get("/categories")
def categories(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    rows=db.query(Transaction.merchant_category,func.count(Transaction.id).label("total"),func.sum(case((Prediction.prediction=="Potential Fraud",1),else_=0)).label("fraud")).join(Prediction).filter(Transaction.user_id==user.id).group_by(Transaction.merchant_category).order_by(func.count(Transaction.id).desc()).all(); return [{"category":r[0],"total":r.total,"fraud":int(r.fraud or 0)} for r in rows]

@router.get("/payment-methods")
def payment_methods(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    rows=db.query(Transaction.payment_method,func.count(Transaction.id).label("total"),func.sum(case((Prediction.prediction=="Potential Fraud",1),else_=0)).label("fraud")).join(Prediction).filter(Transaction.user_id==user.id).group_by(Transaction.payment_method).order_by(func.count(Transaction.id).desc()).all(); return [{"payment_method":r[0],"total":r.total,"fraud":int(r.fraud or 0)} for r in rows]

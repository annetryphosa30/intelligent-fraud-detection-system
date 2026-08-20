import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix
from xgboost import XGBClassifier
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.features import engineer_features
from ml.preprocessing import build_preprocessor

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models"
DATA_DIR = ROOT / "data"


def generate_synthetic(n=12000, seed=42):
    rng = np.random.default_rng(seed)
    categories = np.array(["grocery","electronics","travel","restaurant","online","cash_withdrawal","utilities","gaming"])
    methods = np.array(["card","bank_transfer","wallet","cash"])
    locations = np.array(["New York","London","Singapore","Mumbai","Delhi","Bengaluru","Dubai","Toronto"])
    hours = rng.integers(0,24,n)
    amount = np.exp(rng.normal(4.2, 1.0, n)).clip(5, 50000)
    avg = np.exp(rng.normal(4.0, .55, n)).clip(10, 20000)
    prev = rng.poisson(40,n).clip(0)
    failed = rng.binomial(np.maximum(prev,1), rng.uniform(.01,.10,n))
    dist = rng.exponential(25,n).clip(0,1000)
    intl = rng.binomial(1,.12,n)
    freq = rng.gamma(2,1.8,n)
    account_age = rng.integers(10,2500,n)
    tx_type = rng.choice(["purchase","transfer","withdrawal","refund"],n,p=[.65,.2,.1,.05])
    merchant = rng.choice(categories,n)
    loc = rng.choice(locations,n)
    device = rng.choice(["mobile","desktop","tablet"],n,p=[.65,.25,.1])
    payment = rng.choice(methods,n,p=[.55,.25,.15,.05])
    amount_ratio = amount/np.maximum(avg,1)
    failed_ratio = failed/np.maximum(prev,1)
    unusual = np.isin(hours,[0,1,2,3,4,5,23]).astype(int)
    risk_logit = -4.0 + 1.0*np.log1p(amount_ratio) + 1.0*unusual + 1.2*intl + .012*dist + 2.4*failed_ratio + .12*freq + .0002*np.maximum(amount-1000,0) + .6*(account_age<60) + .7*(merchant=="online") + .5*(payment=="wallet")
    p = 1/(1+np.exp(-risk_logit))
    y = rng.binomial(1,np.clip(p,.002,.97))
    return pd.DataFrame({"amount":amount,"transaction_type":tx_type,"merchant_category":merchant,"location":loc,"device_type":device,"payment_method":payment,"transaction_hour":hours,"account_age_days":account_age,"previous_transaction_count":prev,"average_transaction_amount":avg,"failed_transaction_count":failed,"distance_from_usual_location":dist,"is_international":intl.astype(bool),"transaction_frequency":freq,"is_fraud":y})

def metrics(y, pred, prob):
    return {"precision":round(precision_score(y,pred,zero_division=0),4),"recall":round(recall_score(y,pred,zero_division=0),4),"f1":round(f1_score(y,pred,zero_division=0),4),"roc_auc":round(roc_auc_score(y,prob),4),"pr_auc":round(average_precision_score(y,prob),4),"confusion_matrix":confusion_matrix(y,pred).tolist()}

def main():
    DATA_DIR.mkdir(exist_ok=True); MODEL_DIR.mkdir(exist_ok=True)
    data_path = DATA_DIR/"synthetic_transactions.csv"
    if data_path.exists(): df=pd.read_csv(data_path)
    else: df=generate_synthetic(); df.to_csv(data_path,index=False)
    required = set(["amount","transaction_type","merchant_category","location","device_type","payment_method","transaction_hour","account_age_days","previous_transaction_count","average_transaction_amount","failed_transaction_count","distance_from_usual_location","is_international","transaction_frequency","is_fraud"])
    missing=required-set(df.columns)
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    X=engineer_features(df.drop(columns=["is_fraud"])); y=df["is_fraud"].astype(int)
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.2,stratify=y,random_state=42)
    pre=build_preprocessor()
    baseline=Pipeline([("preprocessor",pre),("model",LogisticRegression(max_iter=1000,class_weight="balanced"))])
    baseline.fit(X_train,y_train); bp=baseline.predict_proba(X_test)[:,1]; bpred=(bp>=.5).astype(int)
    scale=max((y_train==0).sum()/max((y_train==1).sum(),1),1)
    prod=Pipeline([("preprocessor",build_preprocessor()),("model",XGBClassifier(n_estimators=500,max_depth=4,learning_rate=.04,subsample=.9,colsample_bytree=.9,eval_metric="logloss",scale_pos_weight=scale,random_state=42,n_jobs=2))])
    prod.fit(X_train,y_train); pp=prod.predict_proba(X_test)[:,1]
    # Operational threshold chosen to favor recall while keeping false positives manageable.
    threshold=.45; ppred=(pp>=threshold).astype(int)
    bm=metrics(y_test,bpred,bp); pm=metrics(y_test,ppred,pp)
    print("Baseline Logistic Regression:", json.dumps(bm,indent=2)); print("XGBoost:",json.dumps(pm,indent=2))
    import joblib
    joblib.dump(prod,MODEL_DIR/"fraud_model.joblib")
    meta={"algorithm":"XGBoost","version":"xgb-v1","threshold":threshold,"baseline":bm,"production":pm,"synthetic_dataset":True}
    (MODEL_DIR/"model_metadata.json").write_text(json.dumps(meta,indent=2))

if __name__ == "__main__": main()

from ml.inference import FraudPredictor
from app.core.config import settings
def test_model_inference():
    p=FraudPredictor(settings.model_path,settings.model_meta_path)
    payload={"amount":5000,"transaction_type":"purchase","merchant_category":"electronics","location":"Dubai","device_type":"mobile","payment_method":"wallet","transaction_hour":2,"account_age_days":20,"previous_transaction_count":5,"average_transaction_amount":100,"failed_transaction_count":2,"distance_from_usual_location":500,"is_international":True,"transaction_frequency":12}
    prob,score,level,label,factors=p.predict(payload)
    assert 0<=prob<=1 and 0<=score<=100 and level in {'LOW','MEDIUM','HIGH','CRITICAL'} and factors

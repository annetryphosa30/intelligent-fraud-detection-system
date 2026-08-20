import numpy as np
import pandas as pd

CATEGORICAL = ["transaction_type", "merchant_category", "location", "device_type", "payment_method"]
NUMERIC = ["amount", "account_age_days", "previous_transaction_count", "average_transaction_amount", "failed_transaction_count", "distance_from_usual_location", "transaction_frequency", "transaction_hour"]
FEATURES = NUMERIC + CATEGORICAL + ["log_amount", "amount_ratio", "failed_ratio", "unusual_hour", "high_value", "international_flag", "distance_log"]

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x["log_amount"] = np.log1p(x["amount"])
    x["amount_ratio"] = x["amount"] / np.maximum(x["average_transaction_amount"], 1.0)
    x["failed_ratio"] = x["failed_transaction_count"] / np.maximum(x["previous_transaction_count"], 1)
    x["unusual_hour"] = x["transaction_hour"].isin([0,1,2,3,4,5,23]).astype(int)
    x["high_value"] = (x["amount_ratio"] >= 3.0).astype(int)
    x["international_flag"] = x["is_international"].astype(int)
    x["distance_log"] = np.log1p(x["distance_from_usual_location"])
    return x[FEATURES]

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from ml.features import CATEGORICAL, NUMERIC

def build_preprocessor():
    numeric_pipeline = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    categorical_pipeline = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))])
    return ColumnTransformer([("num", numeric_pipeline, NUMERIC + ["log_amount", "amount_ratio", "failed_ratio", "unusual_hour", "high_value", "international_flag", "distance_log"]), ("cat", categorical_pipeline, CATEGORICAL)])

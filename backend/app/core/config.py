from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Intelligent Fraud Detection & Risk Prediction System"
    database_url: str = "postgresql+psycopg://fraud:fraud@postgres:5432/frauddb"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    model_path: str = "models/fraud_model.joblib"
    model_meta_path: str = "models/model_metadata.json"
    max_request_body_bytes: int = 1048576
    model_version: str = "xgb-v1"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

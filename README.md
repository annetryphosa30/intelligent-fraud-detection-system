# Intelligent Fraud Detection & Risk Prediction System

A production-oriented full-stack fraud analytics platform using React, FastAPI, PostgreSQL and a real XGBoost model. The included development dataset is synthetic and clearly marked as such.

## Features
- JWT authentication with bcrypt password hashing
- Transaction validation and PostgreSQL persistence
- Reusable feature engineering shared by training and inference
- Logistic Regression baseline + XGBoost production model
- Imbalance handling with class weighting
- Precision, recall, F1, ROC-AUC, PR-AUC and confusion matrix evaluation
- Probability-driven LOW/MEDIUM/HIGH/CRITICAL risk scoring
- Explainable rule-based contributing factors plus model metadata
- Dashboard analytics from real database queries
- Transaction history and detail pages
- Docker Compose, pytest and environment configuration

## Architecture
React/Vite → Axios REST API → FastAPI services → SQLAlchemy/PostgreSQL
                                  ↘ reusable ML pipeline → XGBoost/joblib

## ML pipeline
1. Synthetic development data is generated if `backend/data/synthetic_transactions.csv` does not exist.
2. Required columns are validated.
3. Features include log amount, amount-to-history ratio, failed ratio, unusual hour, high value, international flag and log distance.
4. Numeric and categorical features are imputed/standardized/one-hot encoded in one sklearn `ColumnTransformer`.
5. Logistic Regression is evaluated as a baseline.
6. XGBoost uses `scale_pos_weight` to address class imbalance.
7. A 0.45 operating threshold is documented in `models/model_metadata.json`; it favors fraud recall while retaining useful precision.
8. The complete preprocessing/model pipeline is persisted to `models/fraud_model.joblib`.

## Included model evaluation
The included artifact was trained from 12,000 synthetic transactions. Metrics can vary if you retrain with a changed dataset or seed. Current saved evaluation includes:
- Logistic Regression: precision 0.3626, recall 0.6680, F1 0.4701, ROC-AUC 0.7551, PR-AUC 0.4868
- XGBoost: precision 0.3628, recall 0.6721, F1 0.4713, ROC-AUC 0.7415, PR-AUC 0.4568

Accuracy is intentionally not used as the primary selection metric because fraud is imbalanced.

## Database schema
`users` stores identities and password hashes. `transactions` stores transaction features. `predictions` stores model outputs and explanations. `model_versions` records algorithm/version and metrics. Foreign keys and indexes are included for user, transaction, timestamp and risk queries.

## API
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/transactions`
- `GET /api/transactions`
- `GET /api/transactions/{transaction_id}`
- `GET /api/predictions/{id}`
- `GET /api/analytics/overview`
- `GET /api/analytics/fraud-trends`
- `GET /api/analytics/risk-distribution`
- `GET /api/analytics/categories`
- `GET /api/models`
- `GET /health`

Swagger/OpenAPI is available at `/docs` when the backend is running.

## Local setup
### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd ..
cp .env.example .env
cd backend
python -m ml.train
uvicorn app.main:app --reload
```

### Frontend
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Docker
From the repository root:
```bash
docker compose up --build
```
Open `http://localhost:5173`; API docs are at `http://localhost:8000/docs`.

The model artifact is already included. To retrain:
```bash
docker compose exec backend python -m ml.train
```

## Testing
```bash
cd backend
pytest -q
```

## Demo flow
1. Register a user.
2. Log in.
3. Submit a transaction from **Analyze Transaction**.
4. The API validates it, engineers features, runs XGBoost, computes risk, stores both transaction and prediction, and returns the result.
5. Open transaction details.
6. Return to the dashboard to see database-derived analytics.

## Security notes
Set a strong random `SECRET_KEY` in production, use HTTPS, restrict CORS to the deployed frontend, put the API behind a reverse proxy/WAF, rotate secrets, add rate limiting, use managed PostgreSQL backups, and never use the synthetic dataset for real financial decisions.

## Future improvements
- SHAP-based per-feature attribution for the XGBoost model
- Alembic migrations
- Redis rate limiting and background model retraining jobs
- Admin/analyst roles and case management
- Drift monitoring and model registry
- Real-world fraud dataset with privacy/compliance review
- CI/CD pipeline with container scanning

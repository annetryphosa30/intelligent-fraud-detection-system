from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.db.session import Base, engine, SessionLocal
from app.models import *
from ml.inference import FraudPredictor

predictor = FraudPredictor(settings.model_path, settings.model_meta_path)
@asynccontextmanager
async def lifespan(app:FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
app=FastAPI(title=settings.app_name,version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in settings.cors_origins.split(",")],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.middleware("http")
async def request_size_limit(request:Request,call_next):
    cl=request.headers.get("content-length")
    if cl and int(cl)>settings.max_request_body_bytes: return JSONResponse(status_code=413,content={"detail":"Request body too large"})
    return await call_next(request)
@app.get("/health")
def health(): return {"status":"ok","model_loaded":predictor.pipeline is not None}
from app.api import auth, transactions, predictions, analytics, models
app.include_router(auth.router); app.include_router(transactions.router); app.include_router(predictions.router); app.include_router(analytics.router); app.include_router(models.router)

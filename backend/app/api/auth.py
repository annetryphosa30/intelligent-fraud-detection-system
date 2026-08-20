from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
router=APIRouter(prefix="/api/auth",tags=["auth"])
@router.post("/register",response_model=TokenResponse,status_code=201)
def register(data:RegisterRequest,db:Session=Depends(get_db)):
    if db.query(User).filter_by(email=data.email.lower()).first(): raise HTTPException(409,"Email already registered")
    user=User(email=data.email.lower(),full_name=data.full_name.strip(),password_hash=hash_password(data.password)); db.add(user); db.commit(); db.refresh(user)
    return TokenResponse(access_token=create_access_token(str(user.id)),user=user)
@router.post("/login",response_model=TokenResponse)
def login(data:LoginRequest,db:Session=Depends(get_db)):
    user=db.query(User).filter_by(email=data.email.lower()).first()
    if not user or not verify_password(data.password,user.password_hash): raise HTTPException(status.HTTP_401_UNAUTHORIZED,"Invalid email or password")
    return TokenResponse(access_token=create_access_token(str(user.id)),user=user)
@router.get("/me",response_model=UserResponse)
def me(user=Depends(get_current_user)): return user

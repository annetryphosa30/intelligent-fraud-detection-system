from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import ModelVersion, User
import json
router=APIRouter(prefix="/api/models",tags=["models"])
@router.get("")
def models(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return [{"version":m.version,"algorithm":m.algorithm,"metrics":json.loads(m.metrics_json),"created_at":m.created_at} for m in db.query(ModelVersion).order_by(ModelVersion.created_at.desc()).all()]

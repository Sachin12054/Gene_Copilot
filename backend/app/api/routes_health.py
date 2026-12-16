import os
import time
from fastapi import APIRouter
from backend.app.config import settings
from backend.app.schemas import HealthResponse
from backend.app.storage.database import get_connection

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse)
def get_health():
    db_connected = False
    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        db_connected = True
    except Exception:
        db_connected = False
        
    return HealthResponse(
        status="healthy" if (os.path.exists(settings.MODEL_PATH) and db_connected) else "degraded",
        model_loaded=os.path.exists(settings.MODEL_PATH),
        preprocessor_loaded=os.path.exists(settings.PREPROCESSOR_PATH),
        clingen_loaded=os.path.exists(settings.CLINGEN_CSV),
        database_connected=db_connected,
        timestamp=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    )

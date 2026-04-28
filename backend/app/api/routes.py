from fastapi import APIRouter

from app.db.database import get_alerts, get_patient

router = APIRouter(prefix="/api")


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "omate-digital-guardian"}


@router.get("/patients/{patient_id}")
def patient_summary(patient_id: str):
    return get_patient(patient_id)


@router.get("/alerts")
def alerts(limit: int = 20):
    return get_alerts(limit=limit)

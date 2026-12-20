import csv
import io
import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.database import get_db
from app.models.user import User
from app.schemas.stats import StatsRead
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services import prediction_service, stats_service, user_service

router = APIRouter(prefix="/admin", tags=["Administration"], dependencies=[Depends(require_admin)])


# ---- Utilisateurs
@router.get("/users", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db)):
    return user_service.list_users(db)


@router.post("/users", response_model=UserRead, status_code=201)
def create_user(body: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db, body)


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: uuid.UUID,
    body: UserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    return user_service.update_user(db, user_id, body, acting_user=admin)


# ---- Dashboard
@router.get("/stats", response_model=StatsRead)
def stats(
    days: int = Query(30, ge=1, le=365, description="Fenêtre du volume quotidien"),
    model_version_id: int | None = Query(None, description="Restreindre à une version de modèle"),
    db: Session = Depends(get_db),
):
    return stats_service.get_stats(db, days=days, model_version_id=model_version_id)


# ---- Export pour réentraînement
@router.get("/export/validated.csv")
def export_validated(db: Session = Depends(get_db)):
    """Prédictions validées (image, classe prédite, classe validée) pour un futur réentraînement."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        ["prediction_id", "image_path", "predicted_class", "validated_class", "confidence",
         "model", "created_at", "validated_at"]
    )
    for p in prediction_service.list_validated(db):
        writer.writerow(
            [p.id, p.image_path, p.predicted_class.name, p.validated_class.name, p.confidence,
             p.model_version.name, p.created_at.isoformat(), p.validated_at.isoformat()]
        )
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="validated_predictions.csv"'},
    )

import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.deps import get_current_user, get_inference
from app.database import get_db
from app.models.user import User
from app.schemas.prediction import ClassRead, PredictionPage, PredictionRead, ValidationRequest
from app.services import prediction_service, storage_service
from app.services.inference_service import InferenceService

router = APIRouter(prefix="/predictions", tags=["Prédictions"])
classes_router = APIRouter(prefix="/classes", tags=["Référentiel"])


@classes_router.get("", response_model=list[ClassRead])
def list_classes(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return prediction_service.list_classes(db)


@router.post("", response_model=PredictionRead, status_code=201)
def create_prediction(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    inference: InferenceService = Depends(get_inference),
):
    """Envoie une photo de safou et retourne la classe prédite."""
    max_bytes = get_settings().max_upload_mb * 1024 * 1024
    data = file.file.read(max_bytes + 1)  # +1 : détecte le dépassement sans tout lire
    prediction = prediction_service.create_prediction(db, user, data, inference)
    return PredictionRead.from_model(prediction)


@router.get("", response_model=PredictionPage)
def list_my_predictions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    validated: bool | None = Query(None, description="Filtrer sur les prédictions validées / non validées"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    items, total = prediction_service.list_user_predictions(db, user, page, page_size, validated)
    return PredictionPage(
        items=[PredictionRead.from_model(p) for p in items], total=total, page=page, page_size=page_size
    )


@router.get("/{prediction_id}", response_model=PredictionRead)
def get_prediction(
    prediction_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return PredictionRead.from_model(prediction_service.get_prediction(db, user, prediction_id))


@router.patch("/{prediction_id}/validation", response_model=PredictionRead)
def validate_prediction(
    prediction_id: uuid.UUID,
    body: ValidationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Confirme (même classe) ou corrige (autre classe) la prédiction."""
    return PredictionRead.from_model(
        prediction_service.validate_prediction(db, user, prediction_id, body.class_id)
    )


@router.get("/{prediction_id}/image")
def get_prediction_image(
    prediction_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    prediction = prediction_service.get_prediction(db, user, prediction_id)
    return FileResponse(storage_service.resolve_path(prediction.image_path))

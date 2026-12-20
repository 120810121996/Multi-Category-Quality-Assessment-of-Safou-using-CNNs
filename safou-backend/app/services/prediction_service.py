import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.exceptions import (
    InvalidImageError,
    NotFoundError,
    PayloadTooLargeError,
    ServiceUnavailableError,
    UnprocessableError,
)
from app.models.plum_class import PlumClass
from app.models.prediction import Prediction
from app.models.user import User, UserRole
from app.services import storage_service
from app.services.inference_service import InferenceService


def list_classes(db: Session) -> list[PlumClass]:
    return list(db.scalars(select(PlumClass).order_by(PlumClass.id)))


def create_prediction(db: Session, user: User, data: bytes, inference: InferenceService) -> Prediction:
    if not data:
        raise InvalidImageError("Fichier vide")
    if len(data) > get_settings().max_upload_mb * 1024 * 1024:
        raise PayloadTooLargeError(f"Image trop volumineuse (maximum {get_settings().max_upload_mb} Mo)")

    image, extension = storage_service.validate_image(data)

    classes = list_classes(db)
    # Les ids de la table classes doivent être exactement les indices de sortie du modèle (0..n-1)
    if [c.id for c in classes] != list(range(len(classes))):
        raise ServiceUnavailableError("La table classes est incohérente avec les sorties du modèle")

    probs = inference.predict(image)
    if len(probs) != len(classes):
        raise ServiceUnavailableError("Le nombre de classes du modèle ne correspond pas à la table classes")

    best = max(range(len(probs)), key=probs.__getitem__)
    prediction = Prediction(
        user_id=user.id,
        model_version_id=inference.model_version_id,
        image_path=storage_service.save_image(data, extension),
        predicted_class_id=classes[best].id,
        confidence=round(probs[best], 4),
        probs={c.name: round(p, 4) for c, p in zip(classes, probs)},
    )
    db.add(prediction)
    db.commit()
    return db.get(Prediction, prediction.id, populate_existing=True)


def get_prediction(db: Session, user: User, prediction_id: uuid.UUID) -> Prediction:
    """Retourne la prédiction si elle appartient à l'utilisateur (ou si c'est un admin)."""
    prediction = db.get(Prediction, prediction_id)
    if prediction is None or (user.role != UserRole.admin and prediction.user_id != user.id):
        raise NotFoundError("Prédiction introuvable")
    return prediction


def list_user_predictions(
    db: Session, user: User, page: int, page_size: int, validated: bool | None
) -> tuple[list[Prediction], int]:
    conditions = [Prediction.user_id == user.id]
    if validated is True:
        conditions.append(Prediction.validated_class_id.is_not(None))
    elif validated is False:
        conditions.append(Prediction.validated_class_id.is_(None))

    total = db.scalar(select(func.count(Prediction.id)).where(*conditions)) or 0
    items = db.scalars(
        select(Prediction)
        .where(*conditions)
        .order_by(Prediction.created_at.desc())
        .limit(page_size)
        .offset((page - 1) * page_size)
    ).all()
    return list(items), total


def validate_prediction(db: Session, user: User, prediction_id: uuid.UUID, class_id: int) -> Prediction:
    prediction = get_prediction(db, user, prediction_id)
    if db.get(PlumClass, class_id) is None:
        raise UnprocessableError("Classe inconnue")
    prediction.validated_class_id = class_id
    prediction.validated_at = datetime.now(timezone.utc)
    db.commit()
    return db.get(Prediction, prediction.id, populate_existing=True)


def list_validated(db: Session) -> list[Prediction]:
    return list(
        db.scalars(
            select(Prediction)
            .where(Prediction.validated_class_id.is_not(None))
            .order_by(Prediction.validated_at)
        )
    )

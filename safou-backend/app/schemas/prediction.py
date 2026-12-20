import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.prediction import Prediction


class ClassRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    label_fr: str


class PredictionRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    image_url: str
    predicted_class: ClassRead
    confidence: float
    probabilities: dict[str, float]
    validated_class: ClassRead | None
    is_validated: bool
    is_correct: bool | None
    model_name: str
    created_at: datetime
    validated_at: datetime | None

    @classmethod
    def from_model(cls, p: Prediction) -> "PredictionRead":
        return cls(
            id=p.id,
            user_id=p.user_id,
            image_url=f"/predictions/{p.id}/image",
            predicted_class=ClassRead.model_validate(p.predicted_class),
            confidence=float(p.confidence),
            probabilities=p.probs,
            validated_class=ClassRead.model_validate(p.validated_class) if p.validated_class else None,
            is_validated=p.is_validated,
            is_correct=p.is_correct,
            model_name=p.model_version.name,
            created_at=p.created_at,
            validated_at=p.validated_at,
        )


class ValidationRequest(BaseModel):
    """Classe confirmée ou corrigée par l'utilisateur."""

    class_id: int = Field(ge=0)


class PredictionPage(BaseModel):
    items: list[PredictionRead]
    total: int
    page: int
    page_size: int

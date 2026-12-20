from datetime import date

from pydantic import BaseModel


class ModelAgreement(BaseModel):
    model_version_id: int
    model_name: str
    total_predictions: int
    validated_count: int
    correct_count: int
    agreement_rate: float | None  # None tant qu'aucune prédiction n'est validée


class ConfusionCell(BaseModel):
    true_class: str       # classe validée (vérité terrain)
    predicted_class: str  # classe prédite par le modèle
    n: int


class DailyVolume(BaseModel):
    day: date
    predictions_count: int
    validated_count: int


class ClassCount(BaseModel):
    class_name: str
    predicted_count: int


class ConfidenceBin(BaseModel):
    lower: float
    upper: float
    count: int


class StatsRead(BaseModel):
    total_predictions: int
    validated_count: int
    validation_rate: float | None
    models: list[ModelAgreement]
    confusion_matrix: list[ConfusionCell]
    daily_volume: list[DailyVolume]
    class_distribution: list[ClassCount]
    confidence_histogram: list[ConfidenceBin]

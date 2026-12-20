"""Indicateurs du dashboard de suivi du modèle (équivalent des vues SQL v_*)."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import Integer, case, cast, func, select
from sqlalchemy.orm import Session, aliased

from app.models.model_version import ModelVersion
from app.models.plum_class import PlumClass
from app.models.prediction import Prediction
from app.schemas.stats import (
    ClassCount,
    ConfidenceBin,
    ConfusionCell,
    DailyVolume,
    ModelAgreement,
    StatsRead,
)

N_BINS = 10


def get_stats(db: Session, days: int = 30, model_version_id: int | None = None) -> StatsRead:
    scope = [Prediction.model_version_id == model_version_id] if model_version_id else []

    total = db.scalar(select(func.count(Prediction.id)).where(*scope)) or 0
    validated = db.scalar(select(func.count(Prediction.validated_class_id)).where(*scope)) or 0

    # --- Concordance par modèle
    correct = case((Prediction.validated_class_id == Prediction.predicted_class_id, 1), else_=0)
    rows = db.execute(
        select(
            ModelVersion.id,
            ModelVersion.name,
            func.count(Prediction.id),
            func.count(Prediction.validated_class_id),
            func.coalesce(func.sum(correct), 0),
        )
        .join(Prediction, Prediction.model_version_id == ModelVersion.id)
        .where(*scope)
        .group_by(ModelVersion.id, ModelVersion.name)
        .order_by(ModelVersion.id)
    ).all()
    models = [
        ModelAgreement(
            model_version_id=r[0],
            model_name=r[1],
            total_predictions=r[2],
            validated_count=r[3],
            correct_count=int(r[4]),
            agreement_rate=round(int(r[4]) / r[3], 4) if r[3] else None,
        )
        for r in rows
    ]

    # --- Matrice de confusion (prédictions validées uniquement)
    true_cls, pred_cls = aliased(PlumClass), aliased(PlumClass)
    confusion = [
        ConfusionCell(true_class=r[0], predicted_class=r[1], n=r[2])
        for r in db.execute(
            select(true_cls.name, pred_cls.name, func.count(Prediction.id))
            .join(true_cls, true_cls.id == Prediction.validated_class_id)
            .join(pred_cls, pred_cls.id == Prediction.predicted_class_id)
            .where(*scope)
            .group_by(true_cls.name, pred_cls.name)
            .order_by(true_cls.name, pred_cls.name)
        )
    ]

    # --- Volume quotidien sur les N derniers jours
    since = datetime.now(timezone.utc) - timedelta(days=days)
    day = func.date(Prediction.created_at)
    daily = [
        DailyVolume(day=r[0], predictions_count=r[1], validated_count=r[2])
        for r in db.execute(
            select(day, func.count(Prediction.id), func.count(Prediction.validated_class_id))
            .where(Prediction.created_at >= since, *scope)
            .group_by(day)
            .order_by(day)
        )
    ]

    # --- Répartition des classes prédites
    distribution = [
        ClassCount(class_name=r[0], predicted_count=r[1])
        for r in db.execute(
            select(PlumClass.name, func.count(Prediction.id))
            .join(Prediction, Prediction.predicted_class_id == PlumClass.id)
            .where(*scope)
            .group_by(PlumClass.id, PlumClass.name)
            .order_by(PlumClass.id)
        )
    ]

    # --- Histogramme des scores de confiance (10 tranches de 0.1)
    bin_expr = cast(func.floor(Prediction.confidence * N_BINS), Integer)
    counts = [0] * N_BINS
    for b, n in db.execute(select(bin_expr, func.count(Prediction.id)).where(*scope).group_by(bin_expr)):
        counts[min(int(b), N_BINS - 1)] += n  # confiance = 1.0 tombe dans la dernière tranche
    histogram = [
        ConfidenceBin(lower=i / N_BINS, upper=(i + 1) / N_BINS, count=c) for i, c in enumerate(counts)
    ]

    return StatsRead(
        total_predictions=total,
        validated_count=validated,
        validation_rate=round(validated / total, 4) if total else None,
        models=models,
        confusion_matrix=confusion,
        daily_volume=daily,
        class_distribution=distribution,
        confidence_histogram=histogram,
    )

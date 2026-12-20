"""Chargement du modèle ResNet-50 et inférence.

Le prétraitement reproduit exactement celui du notebook d'entraînement :
ToTensor -> Resize(224, 224, antialias=False) -> Normalize(ImageNet).
"""
import logging
import threading
from pathlib import Path
from typing import Protocol

from PIL import Image
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings
from app.models.model_version import ModelVersion
from app.models.plum_class import PlumClass

logger = logging.getLogger(__name__)

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
INPUT_SIZE = 224


class InferenceEngine(Protocol):
    def predict_proba(self, image: Image.Image) -> list[float]:
        """Retourne les probabilités des classes, dans l'ordre des indices de sortie."""


class TorchResNetEngine:
    def __init__(self, checkpoint_path: Path, num_classes: int, device: str = "cpu"):
        import timm  # import tardif : torch/timm ne sont requis que pour l'inférence réelle
        import torch
        from torchvision import transforms as T

        self._torch = torch
        self._device = device
        model = timm.create_model("resnet50", pretrained=False, num_classes=num_classes)
        state_dict = torch.load(checkpoint_path, map_location=device)
        model.load_state_dict(state_dict)
        self._model = model.to(device).eval()
        self._tfs = T.Compose(
            [
                T.ToTensor(),
                T.Resize(size=(INPUT_SIZE, INPUT_SIZE), antialias=False),
                T.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
            ]
        )

    def predict_proba(self, image: Image.Image) -> list[float]:
        x = self._tfs(image.convert("RGB")).unsqueeze(0).to(self._device)
        with self._torch.inference_mode():
            probs = self._torch.softmax(self._model(x), dim=1)[0]
        return probs.cpu().tolist()


class InferenceService:
    """Associe un moteur d'inférence à la version de modèle enregistrée en base."""

    def __init__(self, engine: InferenceEngine, model_version_id: int, model_name: str):
        self._engine = engine
        self._lock = threading.Lock()  # un seul calcul à la fois sur le modèle partagé
        self.model_version_id = model_version_id
        self.model_name = model_name

    def predict(self, image: Image.Image) -> list[float]:
        with self._lock:
            return self._engine.predict_proba(image)


def load_inference_service(db: Session, settings: Settings) -> InferenceService | None:
    """Charge le modèle marqué is_active en base. Retourne None si impossible (l'API démarre quand même)."""
    version = db.scalar(select(ModelVersion).where(ModelVersion.is_active.is_(True)))
    if version is None:
        logger.warning("Aucun modèle actif dans la table model_versions")
        return None
    checkpoint = settings.models_dir / version.checkpoint_file
    if not checkpoint.is_file():
        logger.warning("Checkpoint introuvable : %s", checkpoint)
        return None
    try:
        num_classes = len(db.scalars(select(PlumClass.id)).all())
        engine = TorchResNetEngine(checkpoint, num_classes=num_classes, device=settings.device)
    except Exception:
        logger.exception("Impossible de charger le modèle %s", version.name)
        return None
    logger.info("Modèle chargé : %s", version.name)
    return InferenceService(engine, version.id, version.name)

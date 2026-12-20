"""Validation et stockage des images envoyées."""
import io
import uuid
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from app.config import get_settings
from app.core.exceptions import InvalidImageError, NotFoundError

ALLOWED_FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


def validate_image(data: bytes) -> tuple[Image.Image, str]:
    """Vérifie que les octets forment une vraie image JPEG/PNG/WEBP. Retourne (image RGB, extension)."""
    try:
        probe = Image.open(io.BytesIO(data))
        fmt = probe.format
        probe.verify()  # détecte les fichiers corrompus ; invalide l'objet
        image = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception as exc:  # PIL lève plusieurs types d'erreurs selon le défaut
        raise InvalidImageError("Le fichier n'est pas une image lisible") from exc
    if fmt not in ALLOWED_FORMATS:
        raise InvalidImageError("Format non supporté (JPEG, PNG ou WEBP attendus)")
    return image, ALLOWED_FORMATS[fmt]


def save_image(data: bytes, extension: str) -> str:
    """Enregistre l'image et retourne son chemin RELATIF au dossier d'uploads."""
    now = datetime.now(timezone.utc)
    relative = Path(f"{now:%Y}") / f"{now:%m}" / f"{uuid.uuid4()}.{extension}"
    target = get_settings().upload_dir / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return relative.as_posix()


def resolve_path(relative: str) -> Path:
    """Chemin absolu sûr (empêche toute sortie du dossier d'uploads)."""
    root = get_settings().upload_dir.resolve()
    path = (root / relative).resolve()
    if root not in path.parents or not path.is_file():
        raise NotFoundError("Image introuvable")
    return path

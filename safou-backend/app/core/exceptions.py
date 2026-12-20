"""Erreurs métier : levées par les services, converties en réponses HTTP dans main.py."""


class AppError(Exception):
    status_code = 400
    detail = "Erreur"

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.detail
        super().__init__(self.detail)


class NotFoundError(AppError):
    status_code = 404
    detail = "Ressource introuvable"


class ConflictError(AppError):
    status_code = 409
    detail = "Conflit"


class UnauthorizedError(AppError):
    status_code = 401
    detail = "Identifiants invalides"


class ForbiddenError(AppError):
    status_code = 403
    detail = "Accès refusé"


class InvalidImageError(AppError):
    status_code = 422
    detail = "Image invalide"


class PayloadTooLargeError(AppError):
    status_code = 413
    detail = "Fichier trop volumineux"


class ServiceUnavailableError(AppError):
    status_code = 503
    detail = "Service indisponible"


class UnprocessableError(AppError):
    status_code = 422
    detail = "Données invalides"

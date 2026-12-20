from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token
from app.database import get_db
from app.models.user import User
from app.schemas.auth import Token
from app.schemas.user import UserRead
from app.services import user_service

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Connexion : `username` = adresse e-mail."""
    user = user_service.authenticate(db, form.username, form.password)
    if user is None:
        raise UnauthorizedError("E-mail ou mot de passe incorrect")
    return Token(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user

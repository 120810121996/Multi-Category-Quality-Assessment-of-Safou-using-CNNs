"""Crée le premier compte administrateur.

Usage :  python -m scripts.create_admin --email admin@exemple.com --name "Nom Prénom"
"""
import argparse
import getpass
import sys

from app.core.exceptions import AppError
from app.database import SessionLocal
from app.models.user import UserRole
from app.schemas.user import UserCreate
from app.services import user_service


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()

    password = getpass.getpass("Mot de passe (8 caractères minimum) : ")
    if password != getpass.getpass("Confirmer le mot de passe : "):
        print("Les mots de passe ne correspondent pas.")
        return 1

    try:
        data = UserCreate(full_name=args.name, email=args.email, password=password, role=UserRole.admin)
        with SessionLocal() as db:
            user = user_service.create_user(db, data)
    except AppError as exc:
        print(f"Erreur : {exc.detail}")
        return 1
    except ValueError as exc:
        print(f"Données invalides : {exc}")
        return 1

    print(f"Administrateur créé : {user.email}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

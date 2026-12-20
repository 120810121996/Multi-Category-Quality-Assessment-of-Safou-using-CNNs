import io
import os
import tempfile

# Variables d'environnement définies AVANT l'import de l'application
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["UPLOAD_DIR"] = tempfile.mkdtemp(prefix="safou_uploads_")

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.deps import get_inference
from app.core.security import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import ModelVersion, PlumClass, User, UserRole
from app.services.inference_service import InferenceService

CLASSES = ["unripe", "rotten", "unaffected", "cracked", "bruised", "spotted"]


class FakeEngine:
    """Moteur factice : prédit toujours « spotted » avec 80 % de confiance."""

    def predict_proba(self, image):
        probs = [0.04] * 6
        probs[5] = 0.80
        return probs


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(engine, "connect")
    def _add_floor(dbapi_conn, _):  # SQLite n'a pas toujours floor() ; PostgreSQL l'a nativement
        import math
        dbapi_conn.create_function("floor", 1, lambda x: None if x is None else math.floor(x))

    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    with Session() as db:
        db.add_all([PlumClass(id=i, name=n, label_fr=n.capitalize()) for i, n in enumerate(CLASSES)])
        db.add(ModelVersion(id=1, name="resnet50-v1", checkpoint_file="x.pth", test_accuracy=0.9107, is_active=True))
        db.add(User(full_name="Admin", email="admin@test.com", password_hash=hash_password("adminpass1"), role=UserRole.admin))
        db.add(User(full_name="Agri", email="user@test.com", password_hash=hash_password("userpass12"), role=UserRole.user))
        db.commit()
        yield db


@pytest.fixture()
def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_inference] = lambda: InferenceService(FakeEngine(), 1, "resnet50-v1")
    yield TestClient(app)
    app.dependency_overrides.clear()


def login(client, email, password):
    r = client.post("/auth/login", data={"username": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def admin_headers(client):
    return login(client, "admin@test.com", "adminpass1")


@pytest.fixture()
def user_headers(client):
    return login(client, "user@test.com", "userpass12")


def make_image(fmt="JPEG", size=(64, 64)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, (90, 40, 140)).save(buf, format=fmt)
    return buf.getvalue()

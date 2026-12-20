import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.controllers import admin_controller, auth_controller, prediction_controller
from app.core.exceptions import AppError
from app.database import SessionLocal
from app.services.inference_service import load_inference_service

logging.basicConfig(level=logging.INFO)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    with SessionLocal() as db:
        app.state.inference = load_inference_service(db, settings)
    yield


app = FastAPI(title="Safou Classifier API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail}, headers=headers)


app.include_router(auth_controller.router)
app.include_router(prediction_controller.classes_router)
app.include_router(prediction_controller.router)
app.include_router(admin_controller.router)


@app.get("/health", tags=["Santé"])
def health():
    return {"status": "ok", "model_loaded": app.state.inference is not None}

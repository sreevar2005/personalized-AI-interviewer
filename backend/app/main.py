from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analytics, auth, evaluation, interview, resume, transcribe, tts
from app.config import settings
from app.db import Base, engine
from app.models import orm  # noqa: F401  (register ORM models with Base)

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten before production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resume.router)
app.include_router(interview.router)
app.include_router(evaluation.router)
app.include_router(transcribe.router)
app.include_router(analytics.router)
app.include_router(tts.router)


@app.get("/")
def root() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.get("/health")
def health() -> dict:
    return {"status": "healthy"}

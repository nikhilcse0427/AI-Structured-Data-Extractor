import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from movie_parser import Movie, parse_movie_description

app = FastAPI(title="ReelSchema API", version="1.0.0")


def _allowed_origins() -> list[str]:
    raw = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    origins = [origin.strip() for origin in raw.split(",") if origin.strip()]
    # Always allow local Vite during development
    for local in ("http://localhost:5173", "http://127.0.0.1:5173"):
        if local not in origins:
            origins.append(local)
    return origins


app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ParseRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Unstructured movie description")


@app.get("/")
def root():
    return {
        "name": "ReelSchema API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/parse", response_model=Movie)
def parse_movie(body: ParseRequest):
    try:
        return parse_movie_description(body.text.strip())
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

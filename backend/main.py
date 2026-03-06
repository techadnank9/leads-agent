from __future__ import annotations

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.leads import router as leads_router
from backend.routes.metrics import router as metrics_router
from backend.routes.economy import router as economy_router
from backend.routes.discovery import router as discovery_router
from backend.services.container import init_container
from backend.services.env import validate_required_env

load_dotenv()

app = FastAPI(title="Autonomous Lead Generation Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads_router)
app.include_router(metrics_router)
app.include_router(economy_router)
app.include_router(discovery_router)


@app.on_event("startup")
def startup() -> None:
    validate_required_env()
    init_container()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

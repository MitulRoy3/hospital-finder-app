from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers.routes import router
from app.services.graph_service import graph_service

app = FastAPI(
    title="Path Optimized Nearest Hospital Finder",
    description=(
        "Emergency response routing for Purulia, West Bengal using "
        "OpenStreetMap road networks and Ant Colony Optimization."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins + ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
def startup() -> None:
    try:
        graph_service.load()
        graph_service.write_metadata()
    except Exception as exc:  # noqa: BLE001
        print(f"Warning: could not preload graph data: {exc}")


@app.get("/")
def root() -> dict:
    return {
        "message": "Path Optimized Nearest Hospital Finder API",
        "docs": "/docs",
        "health": "/api/health",
    }

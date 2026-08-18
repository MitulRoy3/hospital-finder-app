from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from app.models.schemas import HealthResponse, HospitalsResponse, RouteResult, SimulateResponse
from app.services.graph_service import graph_service
from app.services.routing import find_route, simulate_worst_case_accident

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    if not graph_service.is_loaded:
        try:
            graph_service.load()
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=503, detail=f"Graph data unavailable: {exc}") from exc

    stats = graph_service.stats()
    return HealthResponse(
        status="ok",
        place_name=graph_service.place_name,
        graph_loaded=graph_service.is_loaded,
        hospital_count=stats["hospital_count"],
        node_count=stats["node_count"],
        edge_count=stats["edge_count"],
    )


@router.get("/hospitals", response_model=HospitalsResponse)
def hospitals() -> HospitalsResponse:
    if not graph_service.is_loaded:
        graph_service.load()
    from app.models.schemas import Hospital

    return HospitalsResponse(
        hospitals=[Hospital(**h) for h in graph_service.hospitals()],
        place_name=graph_service.place_name,
    )


@router.get("/hospitals/geojson")
def hospitals_geojson() -> JSONResponse:
    if not graph_service.is_loaded:
        graph_service.load()
    return JSONResponse(graph_service.export_geojson())


@router.get("/route", response_model=RouteResult)
def route(
    lat: float = Query(..., ge=-90, le=90),
    lng: float = Query(..., ge=-180, le=180),
    algorithm: str = Query("aco", pattern="^(aco|dijkstra)$"),
) -> RouteResult:
    try:
        return find_route(lat, lng, algorithm=algorithm)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/simulate", response_model=SimulateResponse)
def simulate(sample_size: int = Query(300, ge=50, le=1000)) -> SimulateResponse:
    try:
        return simulate_worst_case_accident(sample_size=sample_size)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=str(exc)) from exc

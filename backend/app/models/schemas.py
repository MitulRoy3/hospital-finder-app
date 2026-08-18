from pydantic import BaseModel, Field


class LatLng(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)


class Hospital(BaseModel):
    id: str
    name: str
    lat: float
    lng: float
    node_id: int


class RoutePoint(BaseModel):
    lat: float
    lng: float


class RouteMetrics(BaseModel):
    distance_meters: float
    computation_time_ms: float
    nodes_visited: int
    algorithm: str


class RouteResult(BaseModel):
    accident: LatLng
    nearest_hospital: Hospital
    route: list[RoutePoint]
    metrics: RouteMetrics
    dijkstra_distance_meters: float | None = None
    dijkstra_route: list[RoutePoint] | None = None


class SimulateResponse(BaseModel):
    accident: LatLng
    accident_node_id: int
    min_distance_to_hospital_meters: float


class HealthResponse(BaseModel):
    status: str
    place_name: str
    graph_loaded: bool
    hospital_count: int
    node_count: int
    edge_count: int


class HospitalsResponse(BaseModel):
    hospitals: list[Hospital]
    place_name: str

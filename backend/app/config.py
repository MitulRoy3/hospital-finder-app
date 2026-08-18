from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    place_name: str = "Purulia, West Bengal, India"
    data_dir: Path = Path(__file__).resolve().parent.parent / "data"
    graph_cache: str = "purulia_graph.pkl"
    hospitals_cache: str = "purulia_hospitals.geojson"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000", "http://localhost"]

    aco_ants: int = 20
    aco_iterations: int = 100
    aco_alpha: float = 1.0
    aco_beta: float = 2.0
    aco_evaporation: float = 0.5

    class Config:
        env_prefix = "HOSPITAL_FINDER_"


settings = Settings()

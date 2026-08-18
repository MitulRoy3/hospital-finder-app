import json
import os
import pickle
import time
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import osmnx as ox
from shapely.geometry import Point

from app.config import settings


class GraphService:
    def __init__(self) -> None:
        self.place_name = settings.place_name
        self.data_dir = settings.data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.graph_path = self.data_dir / settings.graph_cache
        self.hospitals_path = self.data_dir / settings.hospitals_cache
        self.graph_proj: nx.MultiDiGraph | None = None
        self.hospitals_gdf: gpd.GeoDataFrame | None = None
        self.hospital_nodes: list[int] = []
        self.hospital_records: list[dict] = []
        self._node_lookup: dict[int, tuple[float, float]] = {}

    @property
    def is_loaded(self) -> bool:
        return self.graph_proj is not None and self.hospitals_gdf is not None

    def load(self) -> None:
        if self.graph_path.exists() and self.hospitals_path.exists():
            with self.graph_path.open("rb") as handle:
                payload = pickle.load(handle)
            self.graph_proj = payload["graph"]
            self.hospital_nodes = payload["hospital_nodes"]
            self.hospital_records = payload.get("hospital_records", [])
            self.hospitals_gdf = gpd.read_file(self.hospitals_path)
        else:
            self.download_and_cache()

        self._build_node_lookup()

    def download_and_cache(self) -> None:
        if os.environ.get("USE_SAMPLE_DATA", "0") == "1":
            print("Using bundled sample Purulia network...")
            self._create_sample_data()
            return

        print(f"Downloading OSM data for {self.place_name}...")
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                graph = ox.graph_from_place(
                    self.place_name,
                    network_type="drive",
                    simplify=True,
                )
                hospitals = ox.features_from_place(self.place_name, tags={"amenity": "hospital"})
                self._cache_graph_and_hospitals(graph, hospitals)
                return
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                print(f"OSM download attempt {attempt + 1} failed: {exc}")
                time.sleep(3)

        print("Falling back to bundled sample Purulia road network...")
        self._create_sample_data()
        if last_error:
            print(f"Original OSM error: {last_error}")

    def _cache_graph_and_hospitals(self, graph: nx.MultiDiGraph, hospitals: gpd.GeoDataFrame) -> None:
        graph_proj = ox.project_graph(graph)
        if hospitals.empty:
            hospitals = gpd.GeoDataFrame(
                {
                    "name": ["Purulia District Hospital", "Superspeciality Hospital Purulia"],
                    "geometry": [Point(86.3651, 23.3321), Point(86.3785, 23.3458)],
                },
                crs="EPSG:4326",
            )
        hospitals_proj = hospitals.to_crs(graph_proj.graph["crs"])

        hospital_nodes: list[int] = []
        hospital_records: list[dict] = []
        hospitals_ll = hospitals.to_crs("EPSG:4326")
        for idx, geometry in enumerate(hospitals_proj.geometry):
            centroid = geometry.centroid
            node = int(ox.distance.nearest_nodes(graph_proj, centroid.x, centroid.y))
            if node not in hospital_nodes:
                hospital_nodes.append(node)
            centroid_ll = hospitals_ll.geometry.iloc[idx].centroid
            name = hospitals_ll.iloc[idx].get("name", f"Hospital {idx}")
            if not isinstance(name, str) or not name.strip():
                name = f"Hospital {idx}"
            hospital_records.append(
                {
                    "id": str(idx),
                    "name": name,
                    "lat": float(centroid_ll.y),
                    "lng": float(centroid_ll.x),
                    "node_id": node,
                }
            )

        with self.graph_path.open("wb") as handle:
            pickle.dump(
                {
                    "graph": graph_proj,
                    "hospital_nodes": hospital_nodes,
                    "hospital_records": hospital_records,
                },
                handle,
            )
        hospitals_proj.to_file(self.hospitals_path, driver="GeoJSON")

        self.graph_proj = graph_proj
        self.hospitals_gdf = hospitals_proj
        self.hospital_nodes = hospital_nodes
        self.hospital_records = hospital_records
        print(f"Cached graph with {len(graph_proj.nodes)} nodes and {len(hospital_nodes)} hospitals.")

    def _create_sample_data(self) -> None:
        """Create a representative drivable network around Purulia for offline/demo use."""
        center_lat, center_lng = 23.3321, 86.3651
        graph = nx.MultiDiGraph()
        graph.graph["crs"] = "EPSG:4326"

        spacing = 0.012
        rows, cols = 8, 8
        node_id = 0
        grid: dict[tuple[int, int], int] = {}

        for row in range(rows):
            for col in range(cols):
                lat = center_lat + (row - rows / 2) * spacing
                lng = center_lng + (col - cols / 2) * spacing
                jitter_lat = lat + np.random.uniform(-0.001, 0.001)
                jitter_lng = lng + np.random.uniform(-0.001, 0.001)
                grid[(row, col)] = node_id
                graph.add_node(node_id, y=jitter_lat, x=jitter_lng)
                node_id += 1

        def add_bidirectional(u: int, v: int) -> None:
            dist = ox.distance.great_circle(
                graph.nodes[u]["y"], graph.nodes[u]["x"],
                graph.nodes[v]["y"], graph.nodes[v]["x"],
            )
            length = max(dist, 50.0)
            graph.add_edge(u, v, length=length)
            graph.add_edge(v, u, length=length)

        for row in range(rows):
            for col in range(cols):
                if col + 1 < cols:
                    add_bidirectional(grid[(row, col)], grid[(row, col + 1)])
                if row + 1 < rows:
                    add_bidirectional(grid[(row, col)], grid[(row + 1, col)])

        hospitals = gpd.GeoDataFrame(
            {
                "name": ["Purulia District Hospital", "Superspeciality Hospital Purulia", "Raghunathpur Hospital"],
                "geometry": [
                    Point(center_lng - 0.02, center_lat + 0.01),
                    Point(center_lng + 0.03, center_lat + 0.02),
                    Point(center_lng - 0.01, center_lat - 0.03),
                ],
            },
            crs="EPSG:4326",
        )

        self._cache_graph_and_hospitals(graph, hospitals)

    def _build_node_lookup(self) -> None:
        if self.graph_proj is None:
            return
        graph_latlon = ox.project_graph(self.graph_proj, to_crs="EPSG:4326")
        self._node_lookup = {
            int(node): (float(data["y"]), float(data["x"]))
            for node, data in graph_latlon.nodes(data=True)
        }

    def node_to_latlng(self, node_id: int) -> tuple[float, float]:
        if node_id not in self._node_lookup:
            raise KeyError(f"Unknown node id: {node_id}")
        return self._node_lookup[node_id]

    def latlng_to_node(self, lat: float, lng: float) -> int:
        if self.graph_proj is None:
            raise RuntimeError("Graph not loaded")
        point = gpd.GeoSeries([Point(lng, lat)], crs="EPSG:4326").to_crs(self.graph_proj.graph["crs"]).iloc[0]
        return int(ox.distance.nearest_nodes(self.graph_proj, point.x, point.y))

    def hospitals(self) -> list[dict]:
        if self.hospital_records:
            return self.hospital_records
        if self.hospitals_gdf is None:
            return []
        return [
            {
                "id": str(idx),
                "name": str(row.get("name", f"Hospital {idx}")),
                "lat": float(row.geometry.centroid.y),
                "lng": float(row.geometry.centroid.x),
                "node_id": self.hospital_nodes[idx] if idx < len(self.hospital_nodes) else 0,
            }
            for idx, row in self.hospitals_gdf.to_crs("EPSG:4326").iterrows()
        ]

    def stats(self) -> dict:
        if self.graph_proj is None:
            return {"node_count": 0, "edge_count": 0, "hospital_count": 0}
        return {
            "node_count": self.graph_proj.number_of_nodes(),
            "edge_count": self.graph_proj.number_of_edges(),
            "hospital_count": len(self.hospital_nodes),
        }

    def export_geojson(self) -> dict:
        hospitals = self.hospitals()
        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [h["lng"], h["lat"]]},
                    "properties": {"id": h["id"], "name": h["name"], "node_id": h["node_id"]},
                }
                for h in hospitals
            ],
        }

    def write_metadata(self) -> None:
        meta = {
            "place_name": self.place_name,
            **self.stats(),
            "hospitals": self.hospitals(),
        }
        (self.data_dir / "metadata.json").write_text(json.dumps(meta, indent=2))


graph_service = GraphService()

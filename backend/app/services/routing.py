import random
import time

import networkx as nx

from app.config import settings
from app.models.schemas import Hospital, LatLng, RouteMetrics, RoutePoint, RouteResult, SimulateResponse
from app.services.aco import ant_colony_optimization
from app.services.graph_service import graph_service


def _nodes_to_route(node_path: list[int]) -> list[RoutePoint]:
    return [
        RoutePoint(lat=lat, lng=lng)
        for node in node_path
        for lat, lng in [graph_service.node_to_latlng(node)]
    ]


def _reconstruct_full_path(waypoint_nodes: list[int]) -> list[int]:
    """Connect ACO waypoints with shortest-path segments for a continuous route."""
    if not waypoint_nodes:
        return []
    graph = graph_service.graph_proj
    if graph is None:
        return waypoint_nodes

    full_path = [waypoint_nodes[0]]
    for source, target in zip(waypoint_nodes[:-1], waypoint_nodes[1:]):
        if source == target:
            continue
        try:
            segment = nx.shortest_path(graph, source, target, weight="length")
            full_path.extend(segment[1:])
        except nx.NetworkXNoPath:
            full_path.append(target)
    return full_path


def _path_length(node_path: list[int]) -> float:
    graph = graph_service.graph_proj
    if graph is None or len(node_path) < 2:
        return 0.0
    total = 0.0
    for u, v in zip(node_path[:-1], node_path[1:]):
        data = graph.get_edge_data(u, v)
        if not data:
            continue
        total += min(item.get("length", 0.0) for item in data.values())
    return total


def _nearest_hospital_node(accident_node: int) -> tuple[int, float]:
    graph = graph_service.graph_proj
    if graph is None:
        raise RuntimeError("Graph not loaded")

    best_node = graph_service.hospital_nodes[0]
    best_dist = float("inf")
    for hospital_node in graph_service.hospital_nodes:
        try:
            dist = nx.shortest_path_length(graph, accident_node, hospital_node, weight="length")
            if dist < best_dist:
                best_dist = dist
                best_node = hospital_node
        except nx.NetworkXNoPath:
            continue
    return best_node, best_dist


def find_route(lat: float, lng: float, algorithm: str = "aco") -> RouteResult:
    if not graph_service.is_loaded:
        graph_service.load()

    accident_node = graph_service.latlng_to_node(lat, lng)
    accident = LatLng(lat=lat, lng=lng)
    nearest_node, _ = _nearest_hospital_node(accident_node)

    hospitals = {h["node_id"]: h for h in graph_service.hospitals()}
    hospital_data = hospitals.get(nearest_node)
    if hospital_data is None:
        lat_h, lng_h = graph_service.node_to_latlng(nearest_node)
        hospital_data = {
            "id": str(nearest_node),
            "name": "Nearest Hospital",
            "lat": lat_h,
            "lng": lng_h,
            "node_id": nearest_node,
        }
    nearest_hospital = Hospital(**hospital_data)

    dijkstra_path = nx.shortest_path(
        graph_service.graph_proj, accident_node, nearest_node, weight="length"
    )
    dijkstra_distance = _path_length(dijkstra_path)
    dijkstra_route = _nodes_to_route(dijkstra_path)

    if algorithm == "dijkstra":
        return RouteResult(
            accident=accident,
            nearest_hospital=nearest_hospital,
            route=dijkstra_route,
            metrics=RouteMetrics(
                distance_meters=dijkstra_distance,
                computation_time_ms=0.0,
                nodes_visited=len(dijkstra_path),
                algorithm="dijkstra",
            ),
            dijkstra_distance_meters=dijkstra_distance,
            dijkstra_route=dijkstra_route,
        )

    aco_waypoints, aco_cost, elapsed_ms, nodes_visited = ant_colony_optimization(
        graph_service.graph_proj,
        accident_node,
        [nearest_node],
        num_ants=settings.aco_ants,
        num_iterations=settings.aco_iterations,
        alpha=settings.aco_alpha,
        beta=settings.aco_beta,
        evaporation=settings.aco_evaporation,
    )
    full_path = _reconstruct_full_path(aco_waypoints)
    route_distance = _path_length(full_path) if full_path else aco_cost

    return RouteResult(
        accident=accident,
        nearest_hospital=nearest_hospital,
        route=_nodes_to_route(full_path),
        metrics=RouteMetrics(
            distance_meters=route_distance,
            computation_time_ms=elapsed_ms,
            nodes_visited=nodes_visited,
            algorithm="aco",
        ),
        dijkstra_distance_meters=dijkstra_distance,
        dijkstra_route=dijkstra_route,
    )


def simulate_worst_case_accident(sample_size: int = 300) -> SimulateResponse:
    if not graph_service.is_loaded:
        graph_service.load()

    graph = graph_service.graph_proj
    if graph is None:
        raise RuntimeError("Graph not loaded")

    all_nodes = list(graph.nodes)
    sample_size = min(sample_size, len(all_nodes))
    candidates = random.sample(all_nodes, sample_size)

    farthest_node = candidates[0]
    max_min_distance = -1.0

    for node in candidates:
        min_distance = float("inf")
        for hospital_node in graph_service.hospital_nodes:
            try:
                dist = nx.shortest_path_length(graph, node, hospital_node, weight="length")
                min_distance = min(min_distance, dist)
            except nx.NetworkXNoPath:
                continue
        if min_distance > max_min_distance:
            max_min_distance = min_distance
            farthest_node = node

    lat, lng = graph_service.node_to_latlng(int(farthest_node))
    return SimulateResponse(
        accident=LatLng(lat=lat, lng=lng),
        accident_node_id=int(farthest_node),
        min_distance_to_hospital_meters=max_min_distance,
    )

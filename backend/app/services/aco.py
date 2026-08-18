import random
import time
from collections import defaultdict

import networkx as nx
import numpy as np


def _heuristic(distance: float) -> float:
    if distance <= 0:
        return 1.0
    return 1.0 / distance


def ant_colony_optimization(
    graph: nx.MultiDiGraph,
    start: int,
    targets: list[int],
    *,
    num_ants: int = 20,
    num_iterations: int = 100,
    alpha: float = 1.0,
    beta: float = 2.0,
    evaporation: float = 0.5,
    q: float = 100.0,
    max_steps: int = 500,
) -> tuple[list[int], float, float, int]:
    """Graph-based ACO from start to the nearest reachable target hospital node."""
    start_time = time.perf_counter()
    target_set = set(targets)

    # Precompute shortest-path distances from every node to each target for heuristics.
    target_distances: dict[int, dict[int, float]] = {}
    for target in targets:
        try:
            lengths = nx.single_source_dijkstra_path_length(graph, target, weight="length")
            target_distances[target] = lengths
        except nx.NetworkXError:
            target_distances[target] = {}

    pheromone: dict[tuple[int, int], float] = defaultdict(lambda: 1.0)
    best_path: list[int] = []
    best_cost = float("inf")
    nodes_visited = 0

    def edge_length(u: int, v: int) -> float:
        data = graph.get_edge_data(u, v)
        if not data:
            return float("inf")
        return min(item.get("length", 1.0) for item in data.values())

    def min_target_distance(node: int) -> float:
        best = float("inf")
        for target in targets:
            dist = target_distances.get(target, {}).get(node)
            if dist is not None and dist < best:
                best = dist
        return best

    def choose_next(current: int, visited: set[int]) -> int | None:
        neighbors = [n for n in graph.successors(current) if n not in visited]
        if not neighbors:
            neighbors = list(graph.successors(current))
        if not neighbors:
            return None

        weights = []
        for neighbor in neighbors:
            length = edge_length(current, neighbor)
            if length == float("inf"):
                weights.append(0.0)
                continue
            tau = pheromone[(current, neighbor)] ** alpha
            eta = _heuristic(min_target_distance(neighbor)) ** beta
            weights.append(tau * eta)

        total = sum(weights)
        if total == 0:
            return random.choice(neighbors)
        pick = random.random() * total
        cumulative = 0.0
        for neighbor, weight in zip(neighbors, weights):
            cumulative += weight
            if pick <= cumulative:
                return neighbor
        return neighbors[-1]

    for _ in range(num_iterations):
        iteration_best_path: list[int] = []
        iteration_best_cost = float("inf")

        for _ in range(num_ants):
            current = start
            path = [current]
            visited = {current}
            cost = 0.0
            steps = 0

            while current not in target_set and steps < max_steps:
                nxt = choose_next(current, visited)
                if nxt is None:
                    break
                step_cost = edge_length(current, nxt)
                if step_cost == float("inf"):
                    break
                cost += step_cost
                current = nxt
                path.append(current)
                visited.add(current)
                steps += 1
                nodes_visited += 1

            if current in target_set and cost < iteration_best_cost:
                iteration_best_cost = cost
                iteration_best_path = path

        if iteration_best_path and iteration_best_cost < best_cost:
            best_cost = iteration_best_cost
            best_path = iteration_best_path

        # Evaporate and deposit pheromone on the iteration's best path.
        for key in list(pheromone.keys()):
            pheromone[key] *= (1.0 - evaporation)

        if iteration_best_path:
            deposit = q / max(iteration_best_cost, 1.0)
            for u, v in zip(iteration_best_path[:-1], iteration_best_path[1:]):
                pheromone[(u, v)] += deposit

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    if not best_path:
        # Fallback to Dijkstra if ACO fails to converge.
        best_target = None
        best_len = float("inf")
        for target in targets:
            try:
                length = nx.shortest_path_length(graph, start, target, weight="length")
                if length < best_len:
                    best_len = length
                    best_target = target
            except nx.NetworkXNoPath:
                continue
        if best_target is None:
            return [], float("inf"), elapsed_ms, nodes_visited
        best_path = nx.shortest_path(graph, start, best_target, weight="length")
        best_cost = best_len

    return best_path, best_cost, elapsed_ms, nodes_visited


def matrix_aco(
    dist_matrix: np.ndarray,
    start_index: int,
    target_indices: list[int],
    *,
    num_ants: int = 20,
    num_iterations: int = 100,
    alpha: float = 1.0,
    beta: float = 2.0,
    evaporation: float = 0.5,
) -> tuple[list[int], float]:
    """Matrix-based ACO as described in the project report."""
    n = dist_matrix.shape[0]
    target_set = set(target_indices)
    pheromone = np.ones((n, n))
    heuristic = np.where(dist_matrix > 0, 1.0 / dist_matrix, 0.0)
    np.fill_diagonal(heuristic, 0.0)

    best_path: list[int] = []
    best_cost = float("inf")

    for _ in range(num_iterations):
        for _ in range(num_ants):
            current = start_index
            path = [current]
            visited = {current}
            cost = 0.0

            while current not in target_set and len(path) < n:
                candidates = [j for j in range(n) if j not in visited and dist_matrix[current, j] > 0]
                if not candidates:
                    break
                probs = []
                for j in candidates:
                    probs.append((pheromone[current, j] ** alpha) * (heuristic[current, j] ** beta))
                total = sum(probs)
                if total == 0:
                    nxt = random.choice(candidates)
                else:
                    pick = random.random() * total
                    cumulative = 0.0
                    nxt = candidates[-1]
                    for j, p in zip(candidates, probs):
                        cumulative += p
                        if pick <= cumulative:
                            nxt = j
                            break
                cost += dist_matrix[current, nxt]
                current = nxt
                path.append(current)
                visited.add(current)

            if current in target_set and cost < best_cost:
                best_cost = cost
                best_path = path

        pheromone *= (1.0 - evaporation)
        if best_path:
            deposit = 100.0 / max(best_cost, 1.0)
            for u, v in zip(best_path[:-1], best_path[1:]):
                pheromone[u, v] += deposit

    return best_path, best_cost

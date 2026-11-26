"""
Graph algorithms for Intelligent Courier Route Planning:
1. Dijkstra's Algorithm (with Min-Priority Queue):
   - Computes single-source shortest paths and path reconstruction.
   - Time Complexity: O((V + E) log V).
2. All-Pairs Shortest Path Distance Matrix:
   - Built by executing Dijkstra from each relevant point of interest.
3. Nearest-Neighbor TSP Approximation Algorithm:
   - Solves the Traveling Salesperson Problem (NP-hard) with a greedy approximation.
   - Generates a closed delivery loop starting at Depot, visiting all customer drops, and returning.
4. 2-Opt Local Search Heuristic:
   - Post-optimizes the TSP tour by iteratively eliminating route crossings.
"""
import heapq
from typing import Dict, List, Tuple, Optional, Set
from src.models import RoadGraph


class DijkstraRouter:
    def __init__(self, graph: RoadGraph):
        self.graph = graph

    def compute_shortest_paths(self, source: int) -> Tuple[Dict[int, float], Dict[int, Optional[int]]]:
        """
        Dijkstra's Algorithm using min-heap priority queue.
        Returns:
            - dist: mapping node_id -> shortest distance from source
            - pred: mapping node_id -> predecessor node along optimal path
        """
        dist: Dict[int, float] = {node_id: float('inf') for node_id in self.graph.nodes}
        pred: Dict[int, Optional[int]] = {node_id: None for node_id in self.graph.nodes}

        dist[source] = 0.0
        pq: List[Tuple[float, int]] = [(0.0, source)]

        while pq:
            d_curr, u = heapq.heappop(pq)

            if d_curr > dist[u]:
                continue

            for v, weight in self.graph.get_neighbors(u):
                if dist[u] + weight < dist[v]:
                    dist[v] = dist[u] + weight
                    pred[v] = u
                    heapq.heappush(pq, (dist[v], v))

        return dist, pred

    def reconstruct_path(self, pred: Dict[int, Optional[int]], source: int, target: int) -> List[int]:
        """Reconstructs the node sequence from source to target."""
        if source == target:
            return [source]

        path = []
        curr = target
        while curr is not None:
            path.append(curr)
            if curr == source:
                break
            curr = pred.get(curr)

        if not path or path[-1] != source:
            return []  # Target unreachable
        path.reverse()
        return path

    def get_all_pairs_metric(self, node_subset: List[int]) -> Tuple[Dict[Tuple[int, int], float], Dict[Tuple[int, int], List[int]]]:
        """
        Computes metric distance matrix and physical paths between all nodes in node_subset.
        """
        dist_matrix: Dict[Tuple[int, int], float] = {}
        path_matrix: Dict[Tuple[int, int], List[int]] = {}

        for u in node_subset:
            dist_map, pred_map = self.compute_shortest_paths(u)
            for v in node_subset:
                dist_matrix[(u, v)] = dist_map.get(v, float('inf'))
                path_matrix[(u, v)] = self.reconstruct_path(pred_map, u, v)

        return dist_matrix, path_matrix


class TSPRoutePlanner:
    def __init__(self, graph: RoadGraph):
        self.router = DijkstraRouter(graph)

    def plan_delivery_tour(self, depot_id: int, delivery_nodes: List[int], use_2opt: bool = True) -> Dict:
        """
        Plans delivery tour starting at depot, visiting all delivery_nodes, and returning to depot.
        Uses:
        1. Dijkstra to compute shortest distances between all stops.
        2. Nearest-Neighbor TSP approximation.
        3. Optional 2-Opt local search refinement.
        """
        unique_destinations = sorted(list(set(delivery_nodes)))
        if depot_id in unique_destinations:
            unique_destinations.remove(depot_id)

        all_stops = [depot_id] + unique_destinations
        dist_matrix, path_matrix = self.router.get_all_pairs_metric(all_stops)

        # Nearest-Neighbor TSP Construction
        unvisited = set(unique_destinations)
        tour = [depot_id]
        curr = depot_id

        legs = []
        total_distance = 0.0

        while unvisited:
            next_stop = min(unvisited, key=lambda node: dist_matrix.get((curr, node), float('inf')))
            leg_dist = dist_matrix.get((curr, next_stop), float('inf'))
            leg_path = path_matrix.get((curr, next_stop), [curr, next_stop])

            legs.append({
                "from": curr,
                "to": next_stop,
                "distance_km": round(leg_dist, 2),
                "detailed_path": leg_path
            })
            total_distance += leg_dist
            tour.append(next_stop)
            unvisited.remove(next_stop)
            curr = next_stop

        # Return leg: from last stop back to Central Depot
        return_dist = dist_matrix.get((curr, depot_id), float('inf'))
        return_path = path_matrix.get((curr, depot_id), [curr, depot_id])
        legs.append({
            "from": curr,
            "to": depot_id,
            "distance_km": round(return_dist, 2),
            "detailed_path": return_path
        })
        total_distance += return_dist
        tour.append(depot_id)

        nn_distance = total_distance

        # Apply 2-Opt improvement if enabled and enough nodes exist
        optimized_tour = list(tour)
        if use_2opt and len(unique_destinations) >= 3:
            optimized_tour, opt_distance = self._two_opt(tour, dist_matrix)
            if opt_distance < total_distance:
                total_distance = opt_distance
                # Rebuild legs for optimized tour
                legs = []
                for i in range(len(optimized_tour) - 1):
                    u = optimized_tour[i]
                    v = optimized_tour[i + 1]
                    d = dist_matrix.get((u, v), float('inf'))
                    p = path_matrix.get((u, v), [u, v])
                    legs.append({
                        "from": u,
                        "to": v,
                        "distance_km": round(d, 2),
                        "detailed_path": p
                    })

        return {
            "depot_id": depot_id,
            "stops_visited": unique_destinations,
            "final_tour_sequence": optimized_tour,
            "total_route_length_km": round(total_distance, 2),
            "nearest_neighbor_initial_km": round(nn_distance, 2),
            "legs": legs,
            "dist_matrix": dist_matrix,
        }

    def _two_opt(self, tour: List[int], dist_matrix: Dict[Tuple[int, int], float]) -> Tuple[List[int], float]:
        """
        2-Opt heuristic: Iteratively reverses 2-opt segments if doing so reduces tour distance.
        """
        best_tour = list(tour)
        best_dist = self._calc_tour_distance(best_tour, dist_matrix)
        improved = True

        while improved:
            improved = False
            # tour[0] is depot, tour[-1] is depot
            for i in range(1, len(best_tour) - 2):
                for j in range(i + 1, len(best_tour) - 1):
                    # Try reversing segment between i and j
                    new_tour = best_tour[:i] + best_tour[i:j + 1][::-1] + best_tour[j + 1:]
                    new_dist = self._calc_tour_distance(new_tour, dist_matrix)
                    if new_dist < best_dist - 1e-6:
                        best_tour = new_tour
                        best_dist = new_dist
                        improved = True
                        break
                if improved:
                    break

        return best_tour, best_dist

    @staticmethod
    def _calc_tour_distance(tour: List[int], dist_matrix: Dict[Tuple[int, int], float]) -> float:
        total = 0.0
        for i in range(len(tour) - 1):
            total += dist_matrix.get((tour[i], tour[i + 1]), float('inf'))
        return total

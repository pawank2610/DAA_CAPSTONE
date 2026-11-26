"""
Comprehensive Unit Tests and Correctness Verification:
Tests all algorithmic pillars:
1. Sorting (Merge, Quick, Heap sort)
2. 0/1 Knapsack Dynamic Programming & Optimal Selection
3. Dijkstra's Algorithm Shortest Path & Tree
4. Nearest-Neighbor TSP Tour & 2-Opt Optimization
"""
import unittest
from src.models import Parcel, RoadGraph
from src.sorting import merge_sort, quick_sort, heap_sort, get_sort_key_composite
from src.knapsack import KnapsackSolver
from src.graph import DijkstraRouter, TSPRoutePlanner


class TestCourierAlgorithms(unittest.TestCase):
    def setUp(self):
        # Sample test parcels
        self.parcels = [
            Parcel("P1", "Alice", 1, weight=5, priority=4, deadline_hours=2.0),
            Parcel("P2", "Bob", 2, weight=10, priority=5, deadline_hours=1.0),
            Parcel("P3", "Charlie", 3, weight=3, priority=1, deadline_hours=6.0),
            Parcel("P4", "Diana", 4, weight=7, priority=5, deadline_hours=3.0),
        ]

        # Small triangle road network with known distances
        # 0 -> 1 (4), 1 -> 2 (3), 0 -> 2 (8)
        self.graph = RoadGraph()
        self.graph.add_node(0, "Depot", 0, 0)
        self.graph.add_node(1, "Site A", 3, 0)
        self.graph.add_node(2, "Site B", 3, 4)
        self.graph.add_edge(0, 1, 4.0)
        self.graph.add_edge(1, 2, 3.0)
        self.graph.add_edge(0, 2, 8.0)  # Direct edge is 8, but via Site A is 4+3=7

    def test_sorting_algorithms_identical_ordering(self):
        """Verify Merge Sort, Quick Sort, and Heap Sort produce identically sorted results."""
        m_sorted = merge_sort(self.parcels, key=get_sort_key_composite)
        q_sorted = quick_sort(self.parcels, key=get_sort_key_composite)
        h_sorted = heap_sort(self.parcels, key=get_sort_key_composite)

        m_ids = [p.parcel_id for p in m_sorted]
        q_ids = [p.parcel_id for p in q_sorted]
        h_ids = [p.parcel_id for p in h_sorted]

        self.assertEqual(m_ids, q_ids)
        self.assertEqual(m_ids, h_ids)
        # P2 has priority 5 and deadline 1.0, should be first
        self.assertEqual(m_ids[0], "P2")

    def test_knapsack_optimal_selection(self):
        """Verify 0/1 Knapsack DP selects optimal subset under capacity."""
        # Knapsack capacity = 15 kg
        solver = KnapsackSolver(capacity=15)
        res = solver.solve(self.parcels)

        selected_ids = {p.parcel_id for p in res["selected_parcels"]}
        total_wt = res["total_weight"]

        self.assertLessEqual(total_wt, 15)
        self.assertIn("P2", selected_ids)  # High priority, high value
        self.assertGreater(res["optimal_value"], 0)

    def test_knapsack_zero_capacity_boundary(self):
        """Boundary test: Zero capacity should return 0 items and 0 value."""
        solver = KnapsackSolver(capacity=0)
        res = solver.solve(self.parcels)
        self.assertEqual(res["optimal_value"], 0)
        self.assertEqual(len(res["selected_parcels"]), 0)

    def test_dijkstra_shortest_path(self):
        """Verify Dijkstra finds true shortest path 0 -> 1 -> 2 (dist=7) rather than direct (dist=8)."""
        router = DijkstraRouter(self.graph)
        dist, pred = router.compute_shortest_paths(0)

        self.assertEqual(dist[0], 0.0)
        self.assertEqual(dist[1], 4.0)
        self.assertEqual(dist[2], 7.0)  # 4 + 3 = 7 < 8
        self.assertEqual(pred[2], 1)
        self.assertEqual(pred[1], 0)

        path_0_to_2 = router.reconstruct_path(pred, 0, 2)
        self.assertEqual(path_0_to_2, [0, 1, 2])

    def test_tsp_route_planner(self):
        """Verify TSP plans a valid tour starting and ending at Depot."""
        planner = TSPRoutePlanner(self.graph)
        tour = planner.plan_delivery_tour(depot_id=0, delivery_nodes=[1, 2])

        seq = tour["final_tour_sequence"]
        self.assertEqual(seq[0], 0)
        self.assertEqual(seq[-1], 0)
        self.assertTrue(1 in seq)
        self.assertTrue(2 in seq)
        self.assertGreater(tour["total_route_length_km"], 0)


if __name__ == "__main__":
    unittest.main()

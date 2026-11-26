"""
Benchmarking and performance profiling suite for DAA Capstone:
- Measures runtime of Sorting algorithms across varying input sizes.
- Measures runtime of 0/1 Knapsack Dynamic Programming across items and capacities.
- Measures Dijkstra shortest path and TSP route approximation across graph sizes.
- Exports performance curves to outputs/runtime_analysis.png.
"""
import time
import random
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from typing import List, Dict

from src.models import Parcel, RoadGraph
from src.sorting import merge_sort, quick_sort, heap_sort, get_sort_key_composite
from src.knapsack import KnapsackSolver
from src.graph import DijkstraRouter, TSPRoutePlanner


def generate_benchmark_parcels(count: int, seed: int = 42) -> List[Parcel]:
    rng = random.Random(seed)
    parcels = []
    for i in range(count):
        parcels.append(Parcel(
            parcel_id=f"TEST-PKG-{i:04d}",
            customer_name=f"Customer_{i}",
            destination_node=(i % 15) + 1,
            weight=rng.randint(1, 20),
            priority=rng.randint(1, 5),
            deadline_hours=round(rng.uniform(0.5, 12.0), 1),
            base_fee=round(rng.uniform(10.0, 50.0), 2)
        ))
    return parcels


def benchmark_sorting(sizes: List[int] = None) -> Dict[str, List[float]]:
    if sizes is None:
        sizes = [100, 250, 500, 1000, 2000, 4000, 7500]

    results = {
        "sizes": sizes,
        "merge_sort": [],
        "quick_sort": [],
        "heap_sort": [],
        "python_timsort": []
    }

    for n in sizes:
        dataset = generate_benchmark_parcels(n, seed=n)

        # Merge Sort
        t0 = time.perf_counter()
        _ = merge_sort(dataset, key=get_sort_key_composite)
        t1 = time.perf_counter()
        results["merge_sort"].append((t1 - t0) * 1000)  # ms

        # Quick Sort
        t0 = time.perf_counter()
        _ = quick_sort(dataset, key=get_sort_key_composite)
        t1 = time.perf_counter()
        results["quick_sort"].append((t1 - t0) * 1000)

        # Heap Sort
        t0 = time.perf_counter()
        _ = heap_sort(dataset, key=get_sort_key_composite)
        t1 = time.perf_counter()
        results["heap_sort"].append((t1 - t0) * 1000)

        # Built-in Timsort baseline
        t0 = time.perf_counter()
        _ = sorted(dataset, key=get_sort_key_composite)
        t1 = time.perf_counter()
        results["python_timsort"].append((t1 - t0) * 1000)

    return results


def benchmark_knapsack(item_counts: List[int] = None, capacity: int = 100) -> Dict[str, List[float]]:
    if item_counts is None:
        item_counts = [10, 25, 50, 100, 200, 400, 600]

    results = {
        "counts": item_counts,
        "runtime_ms": [],
        "table_cells": [n * capacity for n in item_counts]
    }

    for n in item_counts:
        dataset = generate_benchmark_parcels(n, seed=100 + n)
        solver = KnapsackSolver(capacity=capacity)
        t0 = time.perf_counter()
        _ = solver.solve(dataset)
        t1 = time.perf_counter()
        results["runtime_ms"].append((t1 - t0) * 1000)

    return results


def generate_benchmark_graph(num_nodes: int, edge_prob: float = 0.35, seed: int = 42) -> RoadGraph:
    rng = random.Random(seed)
    graph = RoadGraph()
    # Add nodes with random coordinates
    for i in range(num_nodes):
        graph.add_node(i, f"Loc_{i}", rng.uniform(-20, 20), rng.uniform(-20, 20))

    # Ensure connected backbone (ring/spanning tree)
    for i in range(num_nodes - 1):
        u, v = i, i + 1
        dist = round(rng.uniform(2.0, 15.0), 2)
        graph.add_edge(u, v, dist)

    # Add random extra edges
    for i in range(num_nodes):
        for j in range(i + 2, num_nodes):
            if rng.random() < edge_prob:
                dist = round(rng.uniform(3.0, 25.0), 2)
                graph.add_edge(i, j, dist)

    return graph


def benchmark_graph_algorithms(node_counts: List[int] = None) -> Dict[str, List[float]]:
    if node_counts is None:
        node_counts = [10, 25, 50, 100, 150, 250, 400]

    results = {
        "nodes": node_counts,
        "dijkstra_ms": [],
        "tsp_nn_ms": []
    }

    for num_nodes in node_counts:
        graph = generate_benchmark_graph(num_nodes, seed=200 + num_nodes)
        router = DijkstraRouter(graph)
        planner = TSPRoutePlanner(graph)

        # Dijkstra from depot
        t0 = time.perf_counter()
        for _ in range(5):
            _ = router.compute_shortest_paths(0)
        t1 = time.perf_counter()
        results["dijkstra_ms"].append(((t1 - t0) / 5) * 1000)

        # TSP over sample stops
        stops_count = min(12, num_nodes - 1)
        stops = list(range(1, stops_count + 1))
        t0 = time.perf_counter()
        _ = planner.plan_delivery_tour(0, stops, use_2opt=True)
        t1 = time.perf_counter()
        results["tsp_nn_ms"].append((t1 - t0) * 1000)

    return results


def run_full_benchmarks_and_plot(output_chart_path: str = "outputs/runtime_analysis.png") -> Dict:
    os.makedirs(os.path.dirname(output_chart_path), exist_ok=True)

    sort_res = benchmark_sorting()
    knap_res = benchmark_knapsack()
    graph_res = benchmark_graph_algorithms()

    # Create 2x2 multi-panel comparison chart
    fig, axs = plt.subplots(2, 2, figsize=(14, 10), dpi=300)

    # Panel 1: Sorting Algorithms Comparison
    ax1 = axs[0, 0]
    ax1.plot(sort_res["sizes"], sort_res["merge_sort"], 'o-', color='#2563eb', label='Merge Sort O(n log n)', linewidth=2)
    ax1.plot(sort_res["sizes"], sort_res["quick_sort"], 's--', color='#ea580c', label='Quick Sort O(n log n)', linewidth=2)
    ax1.plot(sort_res["sizes"], sort_res["heap_sort"], '^-.', color='#059669', label='Heap Sort O(n log n)', linewidth=2)
    ax1.plot(sort_res["sizes"], sort_res["python_timsort"], 'x:', color='#7c3aed', label='Python Timsort (C-impl)', linewidth=1.5)
    ax1.set_title("Sorting Algorithms Execution Time vs Dataset Size (N)", fontsize=11, fontweight='bold')
    ax1.set_xlabel("Number of Parcels (N)", fontsize=9)
    ax1.set_ylabel("Runtime (Milliseconds)", fontsize=9)
    ax1.grid(True, linestyle=':', alpha=0.6)
    ax1.legend(fontsize=8)

    # Panel 2: 0/1 Knapsack Dynamic Programming
    ax2 = axs[0, 1]
    ax2.plot(knap_res["counts"], knap_res["runtime_ms"], 'd-', color='#dc2626', linewidth=2, label='0/1 Knapsack DP (W=100kg)')
    ax2.set_title("0/1 Knapsack DP Runtime vs Number of Parcels (O(N·W))", fontsize=11, fontweight='bold')
    ax2.set_xlabel("Number of Parcels (N)", fontsize=9)
    ax2.set_ylabel("Runtime (Milliseconds)", fontsize=9)
    ax2.grid(True, linestyle=':', alpha=0.6)
    ax2.legend(fontsize=8)

    # Panel 3: Dijkstra Shortest Path vs Graph Vertices
    ax3 = axs[1, 0]
    ax3.plot(graph_res["nodes"], graph_res["dijkstra_ms"], 'o-', color='#0284c7', linewidth=2, label="Dijkstra's (Min-Heap) O((V+E) log V)")
    ax3.set_title("Dijkstra's Algorithm Runtime vs Graph Size |V|", fontsize=11, fontweight='bold')
    ax3.set_xlabel("Total Graph Vertices (|V|)", fontsize=9)
    ax3.set_ylabel("Runtime (Milliseconds)", fontsize=9)
    ax3.grid(True, linestyle=':', alpha=0.6)
    ax3.legend(fontsize=8)

    # Panel 4: Complete TSP Pipeline (Dijkstra Metric + NN + 2-Opt)
    ax4 = axs[1, 1]
    ax4.plot(graph_res["nodes"], graph_res["tsp_nn_ms"], 's-', color='#d97706', linewidth=2, label="TSP Pipeline (All-Pairs + NN + 2-Opt)")
    ax4.set_title("End-to-End Route Planning Runtime vs Network Size", fontsize=11, fontweight='bold')
    ax4.set_xlabel("Graph Vertices (|V|)", fontsize=9)
    ax4.set_ylabel("Runtime (Milliseconds)", fontsize=9)
    ax4.grid(True, linestyle=':', alpha=0.6)
    ax4.legend(fontsize=8)

    plt.suptitle("Intelligent Courier Planning System - Algorithmic Runtime Performance Analysis",
                 fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(output_chart_path, dpi=300)
    plt.close()

    return {
        "sorting": sort_res,
        "knapsack": knap_res,
        "graph": graph_res,
        "chart_saved_to": output_chart_path
    }

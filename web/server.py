"""
Integrated Web Server Backend for Intelligent Courier Planning System.
Uses Python's standard http.server with JSON API routing and static asset serving.
Zero external server dependencies required.
"""
import http.server
import json
import os
import sys
import time
import urllib.parse
from typing import Dict, Any

# Ensure parent directory is in python path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.abspath(os.path.join(current_dir, ".."))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from src.models import Parcel, RoadGraph
from src.sorting import merge_sort, quick_sort, heap_sort, get_sort_key_composite
from src.knapsack import KnapsackSolver
from src.graph import DijkstraRouter, TSPRoutePlanner
from src.visualizer import plot_delivery_route
from src.benchmark import benchmark_sorting, benchmark_knapsack, benchmark_graph_algorithms


def load_dataset_objects(dataset_type: str = "small"):
    if dataset_type == "large":
        p_path = os.path.join(parent_dir, "data", "sample_parcels_large.json")
        g_path = os.path.join(parent_dir, "data", "sample_graph_large.json")
    else:
        p_path = os.path.join(parent_dir, "data", "sample_parcels_small.json")
        g_path = os.path.join(parent_dir, "data", "sample_graph_small.json")

    with open(p_path, "r") as f:
        p_data = json.load(f)
    parcels = [Parcel(**item) for item in p_data]

    with open(g_path, "r") as f:
        g_data = json.load(f)
    graph = RoadGraph()
    for n in g_data["nodes"]:
        graph.add_node(n["node_id"], n["name"], n["x"], n["y"])
    for e in g_data["edges"]:
        graph.add_edge(e["from"], e["to"], e["distance_km"])

    return parcels, graph, g_data


class CourierWebHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # 1. API: Datasets
        if path == "/api/datasets":
            dtype = query.get("type", ["small"])[0]
            parcels, graph, g_data = load_dataset_objects(dtype)
            payload = {
                "dataset_type": dtype,
                "parcels": [p.to_dict() for p in parcels],
                "graph": g_data
            }
            self._send_json(payload)
            return

        # 2. Static outputs (images, traces)
        if path.startswith("/outputs/"):
            rel_path = path.lstrip("/")
            full_path = os.path.join(parent_dir, rel_path)
            if os.path.exists(full_path) and os.path.isfile(full_path):
                ext = os.path.splitext(full_path)[1].lower()
                content_type = "image/png" if ext == ".png" else "text/plain; charset=utf-8"
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                with open(full_path, "rb") as f:
                    content = f.read()
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        # 3. Report files
        if path == "/CAPSTONE_REPORT.md":
            report_path = os.path.join(parent_dir, "CAPSTONE_REPORT.md")
            if os.path.exists(report_path):
                self.send_response(200)
                self.send_header("Content-Type", "text/markdown; charset=utf-8")
                with open(report_path, "rb") as f:
                    content = f.read()
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        # 4. Default: Serve index.html or client_engine.js
        if path == "/client_engine.js":
            js_path = os.path.join(current_dir, "client_engine.js")
            if os.path.exists(js_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/javascript; charset=utf-8")
                with open(js_path, "rb") as f:
                    content = f.read()
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        if path in ["/", "/index.html"]:
            index_path = os.path.join(current_dir, "index.html")
            if os.path.exists(index_path):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                with open(index_path, "rb") as f:
                    content = f.read()
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        params = json.loads(body.decode("utf-8")) if body else {}

        # 1. Run Complete Algorithm Pipeline
        if path == "/api/run":
            dtype = params.get("dataset", "small")
            capacity = int(params.get("capacity", 25 if dtype == "small" else 80))
            sort_algo = params.get("sort_algorithm", "quick")
            use_2opt = bool(params.get("use_2opt", True))

            parcels, graph, g_data = load_dataset_objects(dtype)

            # Phase 2.1: Sorting
            t0 = time.perf_counter()
            if sort_algo == "merge":
                sorted_parcels = merge_sort(parcels, key=get_sort_key_composite)
            elif sort_algo == "heap":
                sorted_parcels = heap_sort(parcels, key=get_sort_key_composite)
            else:
                sorted_parcels = quick_sort(parcels, key=get_sort_key_composite)
            t_sort = (time.perf_counter() - t0) * 1000

            # Benchmarking all 3 sorting algorithms for live comparison
            t0 = time.perf_counter()
            _ = merge_sort(parcels, key=get_sort_key_composite)
            t_merge = (time.perf_counter() - t0) * 1000

            t0 = time.perf_counter()
            _ = quick_sort(parcels, key=get_sort_key_composite)
            t_quick = (time.perf_counter() - t0) * 1000

            t0 = time.perf_counter()
            _ = heap_sort(parcels, key=get_sort_key_composite)
            t_heap = (time.perf_counter() - t0) * 1000

            # Phase 2.2: Knapsack DP
            knapsack_solver = KnapsackSolver(capacity=capacity)
            t0 = time.perf_counter()
            dp_result = knapsack_solver.solve(sorted_parcels)
            t_knapsack = (time.perf_counter() - t0) * 1000

            selected_parcels = dp_result["selected_parcels"]

            # Subsample DP table for fast JSON serialization (max 20 cols)
            raw_dp = dp_result["dp_table"]
            W = capacity
            step = max(1, W // 20)
            sampled_cols = list(range(0, W + 1, step))
            if sampled_cols[-1] != W:
                sampled_cols.append(W)

            formatted_dp_matrix = []
            for i in range(len(raw_dp)):
                row_vals = [raw_dp[i][c] for c in sampled_cols]
                item_label = "Base Case (i=0)" if i == 0 else f"{sorted_parcels[i-1].parcel_id} (w={sorted_parcels[i-1].weight}, v={sorted_parcels[i-1].value})"
                formatted_dp_matrix.append({
                    "item": item_label,
                    "values": row_vals
                })

            # Phase 3: Route Maker & Graph Processing
            destinations = [p.destination_node for p in selected_parcels]
            unique_destinations = sorted(list(set(destinations)))

            router = DijkstraRouter(graph)
            depot_dist, depot_pred = router.compute_shortest_paths(0)
            dijkstra_paths = []
            for dest in unique_destinations:
                node = graph.nodes[dest]
                dijkstra_paths.append({
                    "node_id": dest,
                    "name": node.name,
                    "distance_km": round(depot_dist[dest], 2),
                    "path": router.reconstruct_path(depot_pred, 0, dest)
                })

            planner = TSPRoutePlanner(graph)
            t0 = time.perf_counter()
            tour_data = planner.plan_delivery_tour(depot_id=0, delivery_nodes=unique_destinations, use_2opt=use_2opt)
            t_tsp = (time.perf_counter() - t0) * 1000

            # Generate new route map
            plot_path = os.path.join(parent_dir, "outputs", "route_visualization.png")
            plot_delivery_route(graph, tour_data, output_path=plot_path)

            response_payload = {
                "status": "success",
                "dataset": dtype,
                "capacity": capacity,
                "timing": {
                    "sort_ms": round(t_sort, 4),
                    "merge_sort_ms": round(t_merge, 4),
                    "quick_sort_ms": round(t_quick, 4),
                    "heap_sort_ms": round(t_heap, 4),
                    "knapsack_ms": round(t_knapsack, 4),
                    "tsp_ms": round(t_tsp, 4),
                    "total_pipeline_ms": round(t_sort + t_knapsack + t_tsp, 4)
                },
                "sorting": {
                    "algorithm_used": sort_algo,
                    "sorted_parcels": [p.to_dict() for p in sorted_parcels]
                },
                "knapsack": {
                    "optimal_value": dp_result["optimal_value"],
                    "total_weight": dp_result["total_weight"],
                    "capacity_utilization_pct": dp_result["capacity_utilization_pct"],
                    "selected_parcels": [p.to_dict() for p in selected_parcels],
                    "dp_sampled_columns": sampled_cols,
                    "dp_matrix_sample": formatted_dp_matrix
                },
                "graph": {
                    "nodes": g_data["nodes"],
                    "edges": g_data["edges"],
                    "dijkstra_paths": dijkstra_paths,
                    "tour": {
                        "sequence": tour_data["final_tour_sequence"],
                        "total_distance_km": tour_data["total_route_length_km"],
                        "initial_nn_distance_km": tour_data["nearest_neighbor_initial_km"],
                        "legs": tour_data["legs"]
                    }
                }
            }
            self._send_json(response_payload)
            return

        # 2. Run Benchmarks API
        if path == "/api/benchmark":
            sort_res = benchmark_sorting(sizes=[100, 250, 500, 1000, 2000, 3500])
            knap_res = benchmark_knapsack(item_counts=[10, 25, 50, 100, 150, 250], capacity=100)
            graph_res = benchmark_graph_algorithms(node_counts=[10, 25, 50, 100, 150, 200])

            self._send_json({
                "sorting": sort_res,
                "knapsack": knap_res,
                "graph": graph_res
            })
            return

        self.send_error(404, "Endpoint not found")

    def _send_json(self, data: Dict[str, Any]):
        json_bytes = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(json_bytes)))
        self.end_headers()
        self.wfile.write(json_bytes)


def run_server(port: int = 8000):
    server_address = ("0.0.0.0", port)
    httpd = http.server.HTTPServer(server_address, CourierWebHandler)
    print(f"[*] Intelligent Courier Planning Web Server running at http://localhost:{port}/", flush=True)
    print(f"[*] Serving web dashboard from: {current_dir}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Shutting down server gracefully.", flush=True)
        httpd.server_close()


if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    run_server(port)

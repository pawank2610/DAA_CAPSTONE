"""
Visualization module for Courier Planning System:
- Generates route map visual overlay with matplotlib.
- Visualizes depot, customer nodes, road graph, and the directed TSP tour.
"""
import os
import matplotlib
matplotlib.use('Agg')  # Headless backend for automation
import matplotlib.pyplot as plt
from typing import List, Dict
from src.models import RoadGraph


def plot_delivery_route(graph: RoadGraph, tour_data: Dict, output_path: str = "outputs/route_visualization.png"):
    """
    Renders the road network and highlights the planned delivery tour.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

    # 1. Plot all road network edges (light gray)
    plotted_edges = set()
    for u, neighbors in graph.adj.items():
        node_u = graph.nodes[u]
        for v, dist in neighbors:
            edge = tuple(sorted((u, v)))
            if edge not in plotted_edges:
                plotted_edges.add(edge)
                node_v = graph.nodes[v]
                ax.plot([node_u.x, node_v.x], [node_u.y, node_v.y],
                        color='#cbd5e1', linewidth=1.5, linestyle='--', zorder=1)

    # 2. Plot Tour Legs with directed arrows (vibrant blue/orange)
    legs = tour_data.get("legs", [])
    for idx, leg in enumerate(legs):
        u_id = leg["from"]
        v_id = leg["to"]
        node_u = graph.nodes[u_id]
        node_v = graph.nodes[v_id]

        dx = node_v.x - node_u.x
        dy = node_v.y - node_u.y

        # Draw line segment
        ax.plot([node_u.x, node_v.x], [node_u.y, node_v.y],
                color='#2563eb', linewidth=2.8, zorder=2, alpha=0.85)

        # Draw arrow along the vector
        ax.annotate('', xy=(node_v.x, node_v.y), xytext=(node_u.x, node_u.y),
                    arrowprops=dict(arrowstyle="->", color="#1d4ed8", lw=2, mutation_scale=15),
                    zorder=3)

        # Label the leg sequence step
        mid_x = (node_u.x + node_v.x) / 2
        mid_y = (node_u.y + node_v.y) / 2
        ax.text(mid_x, mid_y, f"#{idx+1} ({leg['distance_km']}km)",
                fontsize=8, fontweight='bold', color='#1e3a8a',
                bbox=dict(boxstyle="round,pad=0.2", facecolor='#eff6ff', edgecolor='#93c5fd', alpha=0.9),
                zorder=4)

    # 3. Plot Nodes
    depot_id = tour_data.get("depot_id", 0)
    stops = set(tour_data.get("stops_visited", []))

    for node_id, node in graph.nodes.items():
        if node_id == depot_id:
            # Depot: Gold star / square
            ax.scatter(node.x, node.y, color='#eab308', edgecolors='#854d0e',
                       s=280, marker='s', zorder=5, label='Central Depot (Start/End)')
            ax.text(node.x, node.y + 0.45, f"DEPOT: {node.name}\n(Node {node_id})",
                    fontsize=9, fontweight='bold', ha='center', color='#713f12',
                    bbox=dict(boxstyle="round,pad=0.25", facecolor='#fef9c3', edgecolor='#facc15'))
        elif node_id in stops:
            # Selected stops: Emerald circle
            ax.scatter(node.x, node.y, color='#10b981', edgecolors='#047857',
                       s=200, marker='o', zorder=5, label='Delivery Stop' if 'Delivery Stop' not in [l.get_label() for l in ax.get_lines()] else "")
            ax.text(node.x, node.y + 0.4, f"Stop: {node.name}\n(Node {node_id})",
                    fontsize=8.5, fontweight='bold', ha='center', color='#065f46',
                    bbox=dict(boxstyle="round,pad=0.2", facecolor='#ecfdf5', edgecolor='#6ee7b7'))
        else:
            # Other network nodes: Light slate
            ax.scatter(node.x, node.y, color='#94a3b8', edgecolors='#475569',
                       s=90, marker='o', zorder=4)
            ax.text(node.x, node.y + 0.35, f"{node.name} (N{node_id})",
                    fontsize=7, color='#475569', ha='center')

    tour_seq = " -> ".join([str(n) for n in tour_data.get("final_tour_sequence", [])])
    tot_dist = tour_data.get("total_route_length_km", 0.0)

    ax.set_title(f"Optimized Courier Delivery Route (Dijkstra + TSP Nearest-Neighbor)\nTotal Route Distance: {tot_dist} km | Sequence: {tour_seq}",
                 fontsize=11, fontweight='bold', pad=15)
    ax.set_xlabel("X Coordinate (km)", fontsize=10)
    ax.set_ylabel("Y Coordinate (km)", fontsize=10)
    ax.grid(True, linestyle=':', alpha=0.6)

    # Unique handles for legend
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    if by_label:
        ax.legend(by_label.values(), by_label.keys(), loc='upper right', framealpha=0.9)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    return output_path

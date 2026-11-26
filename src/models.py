"""
Data models and schemas for Intelligent Courier Planning System.
Defines Parcel, DeliveryNode, RoadGraph, and TripPlan.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional


@dataclass
class Parcel:
    parcel_id: str
    customer_name: str
    destination_node: int
    weight: int  # in kg (integer for 0/1 Knapsack)
    priority: int  # 1 (lowest) to 5 (highest urgency)
    deadline_hours: float  # Delivery deadline from dispatch in hours
    base_fee: float = 10.0

    @property
    def value(self) -> int:
        """
        Utility / Value score for knapsack optimization.
        Balances business urgency (priority) and tight deadlines.
        Higher value = higher imperative to deliver in the upcoming trip.
        """
        # Urgency multiplier: earlier deadline = higher urgency
        deadline_factor = max(1.0, 12.0 / max(0.5, self.deadline_hours))
        calculated_val = int(round(self.priority * 15 + deadline_factor * 8 + self.base_fee))
        return calculated_val

    def to_dict(self) -> dict:
        return {
            "parcel_id": self.parcel_id,
            "customer_name": self.customer_name,
            "destination_node": self.destination_node,
            "weight": self.weight,
            "priority": self.priority,
            "deadline_hours": self.deadline_hours,
            "base_fee": self.base_fee,
            "value": self.value,
        }


@dataclass
class DeliveryNode:
    node_id: int
    name: str
    x: float
    y: float

    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "name": self.name,
            "x": self.x,
            "y": self.y,
        }


class RoadGraph:
    """
    Weighted undirected/directed road network representation.
    Nodes represent Depot (node 0) and customer delivery locations.
    Edges represent road segments with distance in kilometers.
    """
    def __init__(self):
        self.nodes: Dict[int, DeliveryNode] = {}
        self.adj: Dict[int, List[Tuple[int, float]]] = {}

    def add_node(self, node_id: int, name: str, x: float = 0.0, y: float = 0.0):
        self.nodes[node_id] = DeliveryNode(node_id, name, x, y)
        if node_id not in self.adj:
            self.adj[node_id] = []

    def add_edge(self, u: int, v: int, weight: float, bidirectional: bool = True):
        if u not in self.adj:
            self.adj[u] = []
        if v not in self.adj:
            self.adj[v] = []

        self.adj[u].append((v, float(weight)))
        if bidirectional:
            self.adj[v].append((u, float(weight)))

    def get_neighbors(self, u: int) -> List[Tuple[int, float]]:
        return self.adj.get(u, [])

    def num_vertices(self) -> int:
        return len(self.nodes)

    def to_dict(self) -> dict:
        edges = []
        seen = set()
        for u in self.adj:
            for v, w in self.adj[u]:
                edge_id = tuple(sorted((u, v)))
                if edge_id not in seen:
                    seen.add(edge_id)
                    edges.append({"from": u, "to": v, "distance_km": w})
        return {
            "nodes": [n.to_dict() for n in self.nodes.values()],
            "edges": edges,
        }

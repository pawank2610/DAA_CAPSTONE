"""
Generate realistic large datasets for Courier Planning:
- 50 Parcels with varying weights, priorities, deadlines, and destinations.
- 15 Graph nodes with road network connecting regional commercial hubs.
"""
import json
import random

def generate_large_datasets():
    rng = random.Random(2024)

    # 1. Road Graph (15 Nodes)
    nodes = [
        {"node_id": 0, "name": "Central Hub (Depot)", "x": 0.0, "y": 0.0},
        {"node_id": 1, "name": "North Sector Plaza", "x": 2.5, "y": 8.0},
        {"node_id": 2, "name": "East River District", "x": 9.0, "y": 5.0},
        {"node_id": 3, "name": "South Tech Park", "x": 6.0, "y": -7.0},
        {"node_id": 4, "name": "West Heights", "x": -8.0, "y": 4.0},
        {"node_id": 5, "name": "Metro Commerce Center", "x": -4.0, "y": -6.0},
        {"node_id": 6, "name": "Airport Logistics Hub", "x": 12.0, "y": -1.0},
        {"node_id": 7, "name": "University Campus", "x": -3.0, "y": 10.0},
        {"node_id": 8, "name": "Harbor Freight Yard", "x": 8.0, "y": 11.0},
        {"node_id": 9, "name": "Greenfield Suburb", "x": -10.0, "y": -3.0},
        {"node_id": 10, "name": "Industrial Park West", "x": -7.0, "y": -10.0},
        {"node_id": 11, "name": "Downtown Financial Square", "x": 1.0, "y": -3.0},
        {"node_id": 12, "name": "Medical Center Complex", "x": -1.0, "y": 4.0},
        {"node_id": 13, "name": "Railway Terminal", "x": 4.0, "y": 2.0},
        {"node_id": 14, "name": "Silicon Hill", "x": 9.0, "y": -9.0}
    ]

    edges = []
    # Spanning backbone
    for i in range(len(nodes) - 1):
        n1 = nodes[i]
        n2 = nodes[i+1]
        dist = round(((n1["x"] - n2["x"])**2 + (n1["y"] - n2["y"])**2)**0.5 * 1.15, 1)
        edges.append({"from": i, "to": i+1, "distance_km": dist})

    # Radial edges from Depot (0) and major hubs
    radial_targets = [1, 2, 3, 4, 5, 11, 12, 13]
    for target in radial_targets:
        n0 = nodes[0]
        nt = nodes[target]
        dist = round(((n0["x"] - nt["x"])**2 + (n0["y"] - nt["y"])**2)**0.5 * 1.1, 1)
        edges.append({"from": 0, "to": target, "distance_km": dist})

    # Cross connections
    cross_pairs = [(1, 7), (1, 8), (2, 6), (3, 14), (4, 9), (5, 10), (6, 14), (7, 12), (8, 2), (9, 10), (11, 13), (12, 13)]
    for u, v in cross_pairs:
        nu = nodes[u]
        nv = nodes[v]
        dist = round(((nu["x"] - nv["x"])**2 + (nu["y"] - nv["y"])**2)**0.5 * 1.2, 1)
        edges.append({"from": u, "to": v, "distance_km": dist})

    graph_data = {"nodes": nodes, "edges": edges}

    # 2. Parcels (50 Parcels)
    customer_names = [
        "Apex Global", "BioHealth Lab", "CyberCore", "DataDynasty", "EcoLogistics",
        "FastTrack Inc", "GigaWatt Corp", "HyperSpeed", "Innovatech", "JumpStart LLC",
        "Kinetic Solutions", "Lunar Robotics", "Matrix Retail", "Nexus Cloud", "OmniCorp",
        "Prime Delivery", "Quantum AI", "Redline Motors", "Solaris Energy", "Titan Supplies",
        "Urban Styles", "Vortex Media", "WaveForm Tech", "Xenon Labs", "YieldPoint",
        "Zenith Express", "Astra Pharma", "Beacon Financial", "Catalyst Bio", "Delta Dynamics"
    ]

    parcels = []
    for i in range(1, 51):
        c_name = customer_names[(i - 1) % len(customer_names)] + f" #{i}"
        dest = rng.randint(1, 14)
        wt = rng.randint(2, 18)
        priority = rng.choices([1, 2, 3, 4, 5], weights=[0.1, 0.15, 0.3, 0.25, 0.2])[0]
        deadline = round(rng.uniform(1.0, 10.0), 1)
        fee = round(15.0 + priority * 8.0 + rng.uniform(2.0, 15.0), 2)
        parcels.append({
            "parcel_id": f"PKG-{i:03d}",
            "customer_name": c_name,
            "destination_node": dest,
            "weight": wt,
            "priority": priority,
            "deadline_hours": deadline,
            "base_fee": fee
        })

    with open("data/sample_graph_large.json", "w") as f:
        json.dump(graph_data, f, indent=2)

    with open("data/sample_parcels_large.json", "w") as f:
        json.dump(parcels, f, indent=2)

    print("Large datasets successfully generated.")

if __name__ == "__main__":
    generate_large_datasets()

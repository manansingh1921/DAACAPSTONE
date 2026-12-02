"""
Mini-Courier Planner - data layer
Capstone Assignment | Design & Analysis of Algorithms (ETCCDA302)
Student : Manan
Roll No : 2501410079
Program : B.Tech CSE (Cyber Security)

Defines the Parcel record, the Graph (adjacency-list) structure, CSV/JSON
loaders and the random generators used to create the sample datasets.
"""
import csv
import json
import math
import random
from dataclasses import dataclass
from heapq import nsmallest

# Deadlines (hours from dispatch) at or below these limits earn an urgency bonus.
URGENT_HOURS = 6
SEMI_URGENT_HOURS = 12


@dataclass(frozen=True)
class Parcel:
    """One parcel waiting at the depot."""
    parcel_id: str      # e.g. "P01"
    destination: int    # node id of the customer in the road graph
    weight: int         # kg (integer so it can index the DP table)
    value: int          # base delivery value / revenue score
    deadline: int       # hours from dispatch by which it must be delivered
    priority: int       # 1 (low) .. 5 (express)

    @property
    def effective_value(self) -> int:
        """Base value plus an urgency bonus; this is the profit used by the knapsack."""
        if self.deadline <= URGENT_HOURS:
            bonus = 20
        elif self.deadline <= SEMI_URGENT_HOURS:
            bonus = 10
        else:
            bonus = 0
        return self.value + bonus


@dataclass
class Graph:
    """Undirected weighted road graph stored as an adjacency list.

    adj[u] = [(v, weight_km), ...]; node 0 is always the depot.
    names / pos are only used for readable output and for drawing the route map.
    """
    adj: dict
    names: dict
    pos: dict

    @property
    def num_nodes(self) -> int:
        return len(self.adj)

    @property
    def num_edges(self) -> int:
        return sum(len(v) for v in self.adj.values()) // 2

    def name(self, node: int) -> str:
        return self.names.get(node, f"Node {node}")

    def label(self, node: int) -> str:
        return f"{node} ({self.name(node)})"


# ----------------------------------------------------------------- file I/O
def load_parcels(path):
    parcels = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            parcels.append(Parcel(
                parcel_id=row["parcel_id"],
                destination=int(row["destination"]),
                weight=int(row["weight_kg"]),
                value=int(row["value"]),
                deadline=int(row["deadline_hrs"]),
                priority=int(row["priority"]),
            ))
    return parcels


def save_parcels(parcels, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parcel_id", "destination", "weight_kg", "value", "deadline_hrs", "priority"])
        for p in parcels:
            w.writerow([p.parcel_id, p.destination, p.weight, p.value, p.deadline, p.priority])


def graph_from_edges(num_nodes, edges, names=None, pos=None):
    adj = {i: [] for i in range(num_nodes)}
    for u, v, w in edges:
        adj[u].append((v, w))
        adj[v].append((u, w))
    return Graph(adj, names or {}, pos or {})


def load_graph(path):
    with open(path) as f:
        data = json.load(f)
    names = {n["id"]: n["name"] for n in data["nodes"]}
    pos = {n["id"]: (n["x"], n["y"]) for n in data["nodes"]}
    edges = [(e["u"], e["v"], e["w"]) for e in data["edges"]]
    return graph_from_edges(len(data["nodes"]), edges, names, pos)


def save_graph(graph, path):
    seen, edges = set(), []
    for u, nbrs in graph.adj.items():
        for v, w in nbrs:
            key = (min(u, v), max(u, v))
            if key not in seen:
                seen.add(key)
                edges.append({"u": key[0], "v": key[1], "w": w})
    nodes = [{"id": i, "name": graph.name(i), "x": graph.pos[i][0], "y": graph.pos[i][1]}
             for i in range(graph.num_nodes)]
    with open(path, "w") as f:
        json.dump({"nodes": nodes, "edges": edges}, f, indent=1)


# ----------------------------------------------------------------- generators
def generate_graph(num_nodes, seed=1, extra_neighbors=2, size=100):
    """Random connected road network: a nearest-neighbour spanning tree plus a few
    extra edges to each node's closest neighbours (so shortcuts exist)."""
    rng = random.Random(seed)
    pos = {i: (round(rng.uniform(0, size), 1), round(rng.uniform(0, size), 1))
           for i in range(num_nodes)}

    def d(a, b):
        return math.dist(pos[a], pos[b])

    edges = {}

    def add(a, b):
        key = (min(a, b), max(a, b))
        if a != b and key not in edges:
            edges[key] = max(0.1, round(d(a, b) * rng.uniform(1.0, 1.3), 1))

    for i in range(1, num_nodes):                       # guarantees connectivity
        add(i, min(range(i), key=lambda k: d(i, k)))
    for i in range(num_nodes):                          # extra shortcut roads
        near = nsmallest(extra_neighbors, (k for k in range(num_nodes) if k != i),
                         key=lambda k: d(i, k))
        for j in near:
            add(i, j)

    names = {0: "Depot"}
    names.update({i: f"Customer {i}" for i in range(1, num_nodes)})
    return graph_from_edges(num_nodes, [(a, b, w) for (a, b), w in edges.items()], names, pos)


def generate_parcels(n, num_nodes, seed=1):
    """Random parcels; higher priority tends to mean a shorter deadline."""
    rng = random.Random(seed)
    parcels = []
    for i in range(1, n + 1):
        priority = rng.randint(1, 5)
        parcels.append(Parcel(
            parcel_id=f"P{i:04d}" if n > 99 else f"P{i:02d}",
            destination=rng.randint(1, num_nodes - 1),
            weight=rng.randint(1, 15),
            value=priority * 8 + rng.randint(0, 15),
            deadline=rng.randint(2, 8 * (6 - priority)),
            priority=priority,
        ))
    return parcels

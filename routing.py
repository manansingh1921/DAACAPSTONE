"""
Mini-Courier Planner - graph algorithms
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)

dijkstra               : single-source shortest paths, binary heap, O((V+E) log V)
distance_matrix        : runs Dijkstra from every stop -> shortest distance between all stops
nearest_neighbor_tsp   : greedy TSP approximation, O(k^2) for k stops
brute_force_tsp        : exact O(k!) solver used only to measure the approximation quality
bellman_ford           : slow reference implementation used only to verify Dijkstra
"""
import heapq
from itertools import permutations

INF = float("inf")


def dijkstra(graph, source, targets=None):
    """Shortest distance from `source`. If `targets` is given the search stops as soon
    as every target has been settled (early exit). Returns (dist, prev)."""
    dist = {source: 0.0}
    prev = {}
    heap = [(0.0, source)]
    done = set()
    remaining = set(targets) if targets is not None else None
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:                      # stale heap entry
            continue
        done.add(u)
        if remaining is not None:
            remaining.discard(u)
            if not remaining:
                break
        for v, w in graph.adj[u]:
            nd = d + w
            if nd < dist.get(v, INF):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def reconstruct_path(prev, source, target):
    if target == source:
        return [source]
    if target not in prev:
        raise ValueError(f"node {target} is not reachable from {source}")
    path = [target]
    while path[-1] != source:
        path.append(prev[path[-1]])
    path.reverse()
    return path


def distance_matrix(graph, stops):
    """Shortest-path distance between every pair of `stops` (one Dijkstra per stop)."""
    matrix, prevs = {}, {}
    for s in stops:
        dist, prev = dijkstra(graph, s, targets=stops)
        missing = [t for t in stops if t not in dist]
        if missing:
            raise ValueError(f"unreachable stops from {s}: {missing}")
        matrix[s] = {t: dist[t] for t in stops}
        prevs[s] = prev
    return matrix, prevs


def nearest_neighbor_tsp(depot, stops, matrix):
    """Start at the depot, always drive to the closest unvisited stop, then return home."""
    route, total, current = [depot], 0.0, depot
    unvisited = set(stops) - {depot}
    while unvisited:
        nxt = min(unvisited, key=lambda s: (matrix[current][s], s))
        total += matrix[current][nxt]
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    total += matrix[current][depot]
    route.append(depot)
    return route, total


def route_length(route, matrix):
    return sum(matrix[a][b] for a, b in zip(route, route[1:]))


def brute_force_tsp(depot, stops, matrix):
    best_route, best = None, INF
    others = [s for s in stops if s != depot]
    for perm in permutations(others):
        r = [depot, *perm, depot]
        length = route_length(r, matrix)
        if length < best:
            best, best_route = length, r
    return best_route, best


def expand_route(route, prevs):
    """Turn the stop order into the full list of road nodes actually driven."""
    full = [route[0]]
    for a, b in zip(route, route[1:]):
        full.extend(reconstruct_path(prevs[a], a, b)[1:])
    return full


def bellman_ford(graph, source):
    dist = {u: INF for u in graph.adj}
    dist[source] = 0.0
    for _ in range(len(graph.adj) - 1):
        changed = False
        for u, nbrs in graph.adj.items():
            if dist[u] == INF:
                continue
            for v, w in nbrs:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    changed = True
        if not changed:
            break
    return dist

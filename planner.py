"""
Mini-Courier Planner - integrated pipeline
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)

Pipeline:  parcels --merge sort--> urgent-first order
                   --0/1 knapsack DP--> parcels for one van trip
                   --Dijkstra from every stop--> shortest distance between stops
                   --nearest-neighbour TSP--> delivery order --> full road route
"""
from dataclasses import dataclass, field
from time import perf_counter

from knapsack import knapsack_dp
from routing import distance_matrix, expand_route, nearest_neighbor_tsp, reconstruct_path
from sorting import merge_sort, parcel_sort_key

AVG_SPEED_KMPH = 30.0       # assumed van speed for the ETA check
SERVICE_HOURS = 0.1         # 6 minutes spent at every stop


@dataclass
class TripPlan:
    sorted_parcels: list
    selected: list
    leftover: list
    best_value: int
    total_weight: int
    capacity: int
    dp_table: list
    stops: list
    matrix: dict
    prevs: dict
    route: list
    route_length: float
    full_path: list
    etas: dict = field(default_factory=dict)       # stop -> arrival time (hours)
    timings: dict = field(default_factory=dict)    # stage -> seconds


def plan_trip(parcels, graph, capacity, depot=0):
    timings = {}

    t = perf_counter()
    ordered = merge_sort(parcels, key=parcel_sort_key)
    timings["sorting"] = perf_counter() - t

    t = perf_counter()
    best_value, selected, table = knapsack_dp(ordered, capacity)
    timings["knapsack_dp"] = perf_counter() - t
    chosen_ids = {p.parcel_id for p in selected}
    leftover = [p for p in ordered if p.parcel_id not in chosen_ids]

    stops = [depot] + sorted({p.destination for p in selected} - {depot})

    t = perf_counter()
    matrix, prevs = distance_matrix(graph, stops)
    timings["dijkstra_matrix"] = perf_counter() - t

    t = perf_counter()
    route, length = nearest_neighbor_tsp(depot, stops[1:], matrix)
    timings["nn_tsp"] = perf_counter() - t

    full_path = expand_route(route, prevs)

    # Arrival time at each stop (hours after dispatch) for the deadline check.
    etas, clock = {}, 0.0
    for a, b in zip(route, route[1:]):
        clock += matrix[a][b] / AVG_SPEED_KMPH
        if b != depot:
            etas[b] = clock
            clock += SERVICE_HOURS

    return TripPlan(ordered, selected, leftover, best_value,
                    sum(p.weight for p in selected), capacity, table, stops,
                    matrix, prevs, route, length, full_path, etas, timings)


# ----------------------------------------------------------------- reporting
def _parcel_row(p):
    return (f"{p.parcel_id:<7}{p.destination:>5}{p.weight:>8}{p.value:>7}"
            f"{p.effective_value:>8}{p.deadline:>10}{p.priority:>6}")


PARCEL_HEADER = f"{'Parcel':<7}{'Dest':>5}{'Kg':>8}{'Value':>7}{'EffVal':>8}{'Deadline':>10}{'Prio':>6}"


def print_sorted_parcels(plan, limit=None):
    print("\n=== PHASE 2a: PARCELS AFTER MERGE SORT (earliest deadline, then highest priority) ===")
    print(PARCEL_HEADER)
    rows = plan.sorted_parcels if limit is None else plan.sorted_parcels[:limit]
    for p in rows:
        print(_parcel_row(p))
    if limit is not None and len(plan.sorted_parcels) > limit:
        print(f"... ({len(plan.sorted_parcels) - limit} more parcels)")


def print_dp_table(plan, max_cols=26):
    print(f"\n=== PHASE 2b: KNAPSACK DP TABLE  (rows = parcels in sorted order, cols = capacity 0..{plan.capacity}) ===")
    cols = min(plan.capacity, max_cols - 1)
    print(f"{'':<12}" + "".join(f"{w:>4}" for w in range(cols + 1)))
    print(f"{'(no parcel)':<12}" + "".join(f"{v:>4}" for v in plan.dp_table[0][:cols + 1]))
    for i, p in enumerate(plan.sorted_parcels, start=1):
        label = f"{p.parcel_id} w{p.weight} v{p.effective_value}"
        print(f"{label:<12}" + "".join(f"{v:>4}" for v in plan.dp_table[i][:cols + 1]))
    if cols < plan.capacity:
        print(f"(table truncated to {cols + 1} columns for display; the full table has {plan.capacity + 1})")


def print_packing(plan):
    print("\n=== PHASE 2c: PACKING PLAN FOR ONE TRIP ===")
    print(f"Van capacity      : {plan.capacity} kg")
    print(f"Optimal value     : {plan.best_value}")
    print(f"Load carried      : {plan.total_weight} kg ({len(plan.selected)} of {len(plan.sorted_parcels)} parcels)")
    print(PARCEL_HEADER)
    for p in plan.selected:
        print(_parcel_row(p))
    print(f"Left at depot     : {len(plan.leftover)} parcels -> next trip")


def print_route(plan, graph, show_matrix=True):
    print("\n=== PHASE 3a: SHORTEST DISTANCES BETWEEN STOPS (Dijkstra, km) ===")
    if show_matrix and len(plan.stops) <= 10:
        print(f"{'':>6}" + "".join(f"{s:>8}" for s in plan.stops))
        for a in plan.stops:
            print(f"{a:>6}" + "".join(f"{plan.matrix[a][b]:>8.1f}" for b in plan.stops))
    else:
        print(f"({len(plan.stops)} stops - matrix omitted, see Dijkstra paths below)")

    print("\n=== PHASE 3b: DIJKSTRA SHORTEST ROAD PATHS FROM THE DEPOT ===")
    depot = plan.stops[0]
    for s in plan.stops[1:]:
        path = reconstruct_path(plan.prevs[depot], depot, s)
        print(f"Depot -> {graph.label(s)}: {plan.matrix[depot][s]:.1f} km via {' > '.join(map(str, path))}")

    print("\n=== PHASE 3c: NEAREST-NEIGHBOUR DELIVERY ROUTE ===")
    print("Stop order : " + " -> ".join(map(str, plan.route)))
    print("Named      : " + " -> ".join(graph.name(s) for s in plan.route))
    print(f"Road path  : {' > '.join(map(str, plan.full_path))}")
    print(f"Total route length: {plan.route_length:.1f} km")

    print(f"\nDeadline check (avg {AVG_SPEED_KMPH:.0f} km/h, {SERVICE_HOURS*60:.0f} min per stop):")
    late = 0
    for p in plan.selected:
        eta = plan.etas[p.destination]
        ok = eta <= p.deadline
        late += not ok
        print(f"  {p.parcel_id} -> stop {p.destination:<4} ETA {eta:5.2f} h  deadline {p.deadline:>2} h  {'OK' if ok else 'LATE'}")
    print(f"Parcels at risk of missing their deadline: {late}")


def print_timings(plan):
    print("\n=== STAGE RUNTIMES (this run) ===")
    for k, v in plan.timings.items():
        print(f"{k:<18}{v * 1000:>10.3f} ms")

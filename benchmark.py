"""
Mini-Courier Planner - performance testing (Phase 4)
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)

Run:  python benchmark.py
Writes runtime charts to ./results and the raw numbers to results/benchmark_results.json
"""
import json
import os
import random
import statistics
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from data_utils import generate_graph, generate_parcels, load_graph, load_parcels
from knapsack import knapsack_bruteforce, knapsack_dp, knapsack_greedy
from planner import plan_trip
from routing import (bellman_ford, brute_force_tsp, dijkstra, distance_matrix,
                     nearest_neighbor_tsp)
from sorting import insertion_sort, merge_sort, parcel_sort_key

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)
results = {}


def best_time(fn, repeat=3):
    """Smallest wall-clock time (seconds) over `repeat` runs - least affected by noise."""
    best = float("inf")
    for _ in range(repeat):
        t = perf_counter()
        fn()
        best = min(best, perf_counter() - t)
    return best


def line_chart(x, series, title, xlabel, path, logy=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for label, ys in series.items():
        ax.plot(x, [y * 1000 for y in ys], marker="o", label=label)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("runtime (ms)" + (" - log scale" if logy else ""))
    if logy:
        ax.set_yscale("log")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ 1. sorting
print("\n[1/5] Sorting: merge sort vs insertion sort vs Python built-in sorted()")
sizes = [100, 500, 1000, 2000, 4000]
ms, ins, bi = [], [], []
for n in sizes:
    data = generate_parcels(n, 50, seed=n)
    ms.append(best_time(lambda: merge_sort(data, parcel_sort_key)))
    ins.append(best_time(lambda: insertion_sort(data, parcel_sort_key), repeat=1))
    bi.append(best_time(lambda: sorted(data, key=parcel_sort_key)))
    print(f"  n={n:<5} merge={ms[-1]*1000:9.3f} ms   insertion={ins[-1]*1000:10.3f} ms   built-in={bi[-1]*1000:8.3f} ms")
results["sorting"] = {"n": sizes, "merge_s": ms, "insertion_s": ins, "builtin_s": bi}
line_chart(sizes, {"Merge sort  O(n log n)": ms, "Insertion sort  O(n^2)": ins, "Python sorted()": bi},
           "Parcel sorting runtime vs number of parcels", "number of parcels (n)",
           os.path.join(RES, "chart_sorting.png"))

# ------------------------------------------------------------------ 2. knapsack
print("\n[2/5] Knapsack DP: growth with n (C=200) and with capacity (n=200)")
ns = [50, 100, 200, 400, 800]
dp_n = []
for n in ns:
    data = merge_sort(generate_parcels(n, 50, seed=n), parcel_sort_key)
    dp_n.append(best_time(lambda: knapsack_dp(data, 200)))
    print(f"  n={n:<4} C=200  DP={dp_n[-1]*1000:9.3f} ms")
caps = [50, 100, 200, 400, 800]
dp_c = []
data200 = merge_sort(generate_parcels(200, 50, seed=11), parcel_sort_key)
for c in caps:
    dp_c.append(best_time(lambda: knapsack_dp(data200, c)))
    print(f"  n=200  C={c:<4} DP={dp_c[-1]*1000:9.3f} ms")

print("  DP vs brute force (capacity 40):")
bf_n = [10, 14, 18]
bf_t, dp_t, same = [], [], []
for n in bf_n:
    data = generate_parcels(n, 20, seed=100 + n)
    dp_t.append(best_time(lambda: knapsack_dp(data, 40)))
    bf_t.append(best_time(lambda: knapsack_bruteforce(data, 40), repeat=1))
    same.append(knapsack_dp(data, 40)[0] == knapsack_bruteforce(data, 40))
    print(f"  n={n:<3} DP={dp_t[-1]*1000:9.4f} ms   brute force={bf_t[-1]*1000:10.3f} ms   same optimum: {same[-1]}")
results["knapsack"] = {"n": ns, "dp_n_s": dp_n, "capacity": caps, "dp_c_s": dp_c,
                       "bf_n": bf_n, "bf_s": bf_t, "dp_small_s": dp_t, "bf_matches_dp": same}

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
axes[0].plot(ns, [t * 1000 for t in dp_n], marker="o", color="#2e86ab")
axes[0].set_title("DP runtime vs parcels (capacity 200)")
axes[0].set_xlabel("number of parcels (n)")
axes[1].plot(caps, [t * 1000 for t in dp_c], marker="o", color="#d1495b")
axes[1].set_title("DP runtime vs capacity (200 parcels)")
axes[1].set_xlabel("van capacity C (kg)")
for a in axes:
    a.set_ylabel("runtime (ms)")
    a.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(RES, "chart_knapsack.png"), dpi=150)
plt.close(fig)
line_chart(bf_n, {"DP  O(nC)": dp_t, "Brute force  O(2^n)": bf_t},
           "Knapsack: DP vs brute force", "number of parcels (n)",
           os.path.join(RES, "chart_knapsack_vs_bruteforce.png"), logy=True)

# ------------------------------------------------------------------ 3. dijkstra
print("\n[3/5] Dijkstra on random road networks (full single-source run)")
vs = [100, 250, 500, 1000, 1500]
dj, edge_counts = [], []
for v in vs:
    g = generate_graph(v, seed=v)
    edge_counts.append(g.num_edges)
    dj.append(best_time(lambda: dijkstra(g, 0)))
    print(f"  V={v:<5} E={g.num_edges:<5} Dijkstra={dj[-1]*1000:9.3f} ms")
results["dijkstra"] = {"V": vs, "E": edge_counts, "dijkstra_s": dj}
line_chart(vs, {"Dijkstra (binary heap)": dj}, "Dijkstra runtime vs number of locations",
           "number of locations (V)", os.path.join(RES, "chart_dijkstra.png"))

# ------------------------------------------------------------------ 4. TSP
print("\n[4/5] Distance matrix + nearest-neighbour TSP (500-location graph)")
g500 = generate_graph(500, seed=3)
ks = [5, 10, 20, 40, 80, 160]
t_mat, t_nn = [], []
for k in ks:
    stops = [0] + random.Random(k).sample(range(1, 500), k)
    t_mat.append(best_time(lambda: distance_matrix(g500, stops)))
    m, _ = distance_matrix(g500, stops)
    t_nn.append(best_time(lambda: nearest_neighbor_tsp(0, stops[1:], m)))
    print(f"  k={k:<4} matrix (k+1 Dijkstra runs)={t_mat[-1]*1000:9.3f} ms   NN tour={t_nn[-1]*1000:8.4f} ms")
results["tsp"] = {"k": ks, "matrix_s": t_mat, "nn_s": t_nn}
line_chart(ks, {"Distance matrix (Dijkstra x (k+1))": t_mat, "Nearest-neighbour tour": t_nn},
           "Route building runtime vs number of delivery stops", "delivery stops (k)",
           os.path.join(RES, "chart_tsp.png"), logy=True)

# ------------------------------------------------------------------ 5. pipeline
print("\n[5/5] End-to-end pipeline, stage by stage")
datasets = {
    "small\n12 parcels / 10 nodes": (load_parcels(os.path.join(HERE, "datasets", "small_parcels.csv")),
                                      load_graph(os.path.join(HERE, "datasets", "small_graph.json")), 25),
    "large\n200 parcels / 60 nodes": (load_parcels(os.path.join(HERE, "datasets", "large_parcels.csv")),
                                       load_graph(os.path.join(HERE, "datasets", "large_graph.json")), 40),
    "x-large\n1000 parcels / 500 nodes": (generate_parcels(1000, 500, seed=21), generate_graph(500, seed=21), 300),
}
stage_names = ["sorting", "knapsack_dp", "dijkstra_matrix", "nn_tsp"]
pipeline = {}
for label, (parcels, graph, cap) in datasets.items():
    runs = [plan_trip(parcels, graph, cap) for _ in range(5)]
    best = {s: min(r.timings[s] for r in runs) for s in stage_names}
    last = runs[-1]
    pipeline[label.replace("\n", " ")] = {
        "stage_s": best, "parcels": len(parcels), "capacity": cap,
        "selected": len(last.selected), "stops": len(last.stops) - 1,
        "route_km": round(last.route_length, 1), "best_value": last.best_value}
    print(f"  {label.replace(chr(10), ' ')}: selected {len(last.selected)} parcels, {len(last.stops)-1} stops, "
          f"route {last.route_length:.1f} km | " + ", ".join(f"{s}={best[s]*1000:.3f} ms" for s in stage_names))
results["pipeline"] = pipeline

fig, ax = plt.subplots(figsize=(8, 4.6))
width = 0.25
labels = list(datasets.keys())
for i, label in enumerate(labels):
    vals = [pipeline[label.replace("\n", " ")]["stage_s"][s] * 1000 for s in stage_names]
    ax.bar([x + (i - 1) * width for x in range(len(stage_names))], vals, width, label=label.replace("\n", ", "))
ax.set_xticks(range(len(stage_names)))
ax.set_xticklabels(["Merge sort", "Knapsack DP", "Dijkstra\n(all stops)", "NN TSP"])
ax.set_yscale("log")
ax.set_ylabel("runtime (ms) - log scale")
ax.set_title("Runtime of each pipeline stage on three dataset sizes")
ax.grid(alpha=0.3, axis="y")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(RES, "chart_pipeline_stages.png"), dpi=150)
plt.close(fig)

# ------------------------------------------------------------------ correctness evidence
print("\n[Correctness evidence]")
data = generate_parcels(1000, 50, seed=5)
c_sort = merge_sort(data, parcel_sort_key) == sorted(data, key=parcel_sort_key)
print(f"  merge sort == sorted() on 1000 parcels          : {c_sort}")

g = generate_graph(300, seed=4)
c_dij = all(abs(dijkstra(g, s)[0][v] - bellman_ford(g, s)[v]) < 1e-6 for s in (0, 50, 120, 250) for v in g.adj)
print(f"  Dijkstra == Bellman-Ford (300 nodes, 4 sources) : {c_dij}")

c_dp = all(knapsack_dp(p, 30)[0] == knapsack_bruteforce(p, 30)
           for p in (generate_parcels(n, 20, seed=s) for n, s in [(8, 1), (10, 2), (12, 3), (14, 4)]))
print(f"  DP optimum == brute force (n=8..14)             : {c_dp}")

greedy_gap = []
for s in range(30):
    p = generate_parcels(30, 20, seed=500 + s)
    greedy_gap.append(knapsack_dp(p, 40)[0] - knapsack_greedy(p, 40)[0])
print(f"  DP minus greedy value over 30 instances         : mean {statistics.mean(greedy_gap):.1f}, "
      f"min {min(greedy_gap)}, DP better in {sum(x > 0 for x in greedy_gap)}/30")

ratios = []
for s in range(30):
    gg = generate_graph(40, seed=s)
    stops = [0] + random.Random(s).sample(range(1, 40), 7)
    m, _ = distance_matrix(gg, stops)
    _, nn_len = nearest_neighbor_tsp(0, stops[1:], m)
    _, opt = brute_force_tsp(0, stops, m)
    ratios.append(nn_len / opt)
print(f"  NN tour / optimal tour (30 instances, 7 stops)  : mean {statistics.mean(ratios):.3f}, "
      f"worst {max(ratios):.3f}, optimal in {sum(r < 1 + 1e-9 for r in ratios)}/30")
results["correctness"] = {
    "merge_sort_matches_builtin": c_sort, "dijkstra_matches_bellman_ford": c_dij, "dp_matches_bruteforce": c_dp,
    "dp_minus_greedy_mean": statistics.mean(greedy_gap), "dp_better_than_greedy_count": sum(x > 0 for x in greedy_gap),
    "nn_ratio_mean": statistics.mean(ratios), "nn_ratio_worst": max(ratios),
    "nn_optimal_count": sum(r < 1 + 1e-9 for r in ratios)}

with open(os.path.join(RES, "benchmark_results.json"), "w") as f:
    json.dump(results, f, indent=1)
print("\nCharts and benchmark_results.json saved in ./results")

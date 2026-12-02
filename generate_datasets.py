"""
Creates the sample datasets in ./datasets  (run once; files are already included).
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)
"""
import json
import os

from data_utils import (Parcel, generate_graph, generate_parcels, graph_from_edges,
                        save_graph, save_parcels)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datasets")
os.makedirs(OUT, exist_ok=True)

# ---- small hand-made dataset: 10 locations around Gurugram, 12 parcels --------------
NODES = [
    (0, "Depot (KRMU Campus)", 12, 0), (1, "Sector 14 Market", 2, 8), (2, "Sector 29", 18, 7),
    (3, "Cyber Hub", 28, 10), (4, "MG Road", 11, 10), (5, "Sushant Lok", 5, 15),
    (6, "DLF Phase 3", 19, 15), (7, "Golf Course Road", 14, 20), (8, "Udyog Vihar", 24, 19),
    (9, "Sector 56", 25, 3),
]
EDGES = [(0, 1, 9.0), (0, 2, 8.5), (0, 4, 12.0), (1, 4, 7.5), (1, 5, 8.0), (2, 4, 4.5),
         (2, 3, 8.0), (2, 9, 6.0), (3, 6, 4.0), (3, 9, 5.5), (4, 5, 5.0), (4, 6, 7.0),
         (5, 7, 6.5), (6, 7, 5.0), (6, 8, 6.0), (7, 8, 4.5), (8, 9, 7.5)]
g = graph_from_edges(len(NODES), EDGES,
                     {i: n for i, n, _, _ in NODES}, {i: (x, y) for i, _, x, y in NODES})
save_graph(g, os.path.join(OUT, "small_graph.json"))

#            id   dest kg  val dl pr
SMALL = [("P01", 3, 8, 40, 4, 5), ("P02", 1, 5, 25, 8, 3), ("P03", 6, 7, 35, 6, 4),
         ("P04", 2, 4, 20, 24, 2), ("P05", 4, 6, 30, 10, 4), ("P06", 9, 9, 45, 12, 5),
         ("P07", 5, 3, 12, 30, 1), ("P08", 7, 5, 28, 16, 3), ("P09", 8, 10, 50, 20, 5),
         ("P10", 3, 2, 10, 48, 1), ("P11", 6, 6, 22, 36, 2), ("P12", 2, 7, 33, 9, 4)]
save_parcels([Parcel(*row) for row in SMALL], os.path.join(OUT, "small_parcels.csv"))

# ---- larger generated dataset: 60 locations on a 30 km x 30 km map, 200 parcels -----------------------------
save_graph(generate_graph(60, seed=7, size=30), os.path.join(OUT, "large_graph.json"))
save_parcels(generate_parcels(200, 60, seed=7), os.path.join(OUT, "large_parcels.csv"))
print("datasets written to", OUT)

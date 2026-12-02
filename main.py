"""
Mini-Courier Planner - command-line demo
Capstone Assignment | Design & Analysis of Algorithms (ETCCDA302)
Student : Manan
Roll No : 2501410079
Program : B.Tech CSE (Cyber Security)

Usage examples
    python main.py                                   # small dataset, capacity 25 kg
    python main.py --dataset large --capacity 100    # larger dataset
    python main.py --parcels my.csv --graph my.json --capacity 40 --plot route.png
"""
import argparse
import os

from data_utils import load_graph, load_parcels
from planner import (plan_trip, print_dp_table, print_packing, print_route,
                     print_sorted_parcels, print_timings)
from visualize import plot_route

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CAPACITY = {"small": 25, "large": 40}


def banner():
    print("=" * 78)
    print(" MINI-COURIER PLANNER  |  Capstone: Design & Analysis of Algorithms (ETCCDA302)")
    print(" Student : Manan   Roll No : 2501410079   Program : B.Tech CSE (Cyber Security)")
    print("=" * 78)


def main():
    ap = argparse.ArgumentParser(description="Mini-Courier Planner")
    ap.add_argument("--dataset", choices=["small", "large"], default="small",
                    help="bundled dataset to use (ignored if --parcels/--graph are given)")
    ap.add_argument("--parcels", help="parcel CSV file")
    ap.add_argument("--graph", help="road graph JSON file")
    ap.add_argument("--capacity", type=int, help="van capacity in kg")
    ap.add_argument("--plot", help="save a route map PNG to this path")
    ap.add_argument("--no-dp-table", action="store_true", help="do not print the DP table")
    args = ap.parse_args()

    parcels_path = args.parcels or os.path.join(HERE, "datasets", f"{args.dataset}_parcels.csv")
    graph_path = args.graph or os.path.join(HERE, "datasets", f"{args.dataset}_graph.json")
    capacity = args.capacity or DEFAULT_CAPACITY[args.dataset]

    parcels = load_parcels(parcels_path)
    graph = load_graph(graph_path)

    banner()
    print(f"Parcels file : {os.path.basename(parcels_path)} ({len(parcels)} parcels)")
    print(f"Graph file   : {os.path.basename(graph_path)} ({graph.num_nodes} locations, {graph.num_edges} roads)")
    print(f"Van capacity : {capacity} kg   |   Depot: node 0")

    plan = plan_trip(parcels, graph, capacity)

    print_sorted_parcels(plan, limit=15)
    if not args.no_dp_table and len(plan.sorted_parcels) <= 20:
        print_dp_table(plan)
    print_packing(plan)
    print_route(plan, graph)
    print_timings(plan)

    if args.plot:
        plot_route(graph, plan, args.plot, title=f"Delivery route - {os.path.basename(parcels_path)}")
        print(f"\nRoute map saved to {args.plot}")


if __name__ == "__main__":
    main()

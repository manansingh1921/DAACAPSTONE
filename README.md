# DAACAPSTONE
Capstone Assignment - Design & Analysis of Algorithms (ETCCDA302), K.R. Mangalam University Student: Amrik Singh | Roll No: 2501410084 | Program: B.Tech CSE (Cyber Security)

Given parcels and a road graph, the program (1) sorts parcels by urgency, (2) chooses the most valuable set that fits the van with 0/1 knapsack DP, (3) finds shortest paths with Dijkstra, (4) orders the stops with a nearest-neighbour TSP approximation, and (5) benchmarks every stage.
Files
File 	Purpose
data_utils.py 	Parcel / Graph classes, CSV+JSON loaders, random generators
sorting.py 	Merge sort (used) and insertion sort (baseline)
knapsack.py 	0/1 knapsack DP with table + trace-back, greedy and brute-force checkers
routing.py 	Dijkstra, distance matrix, nearest-neighbour TSP, brute-force TSP, Bellman-Ford (verification)
planner.py 	Integrated pipeline plan_trip() and console reports
main.py 	Command-line demo
benchmark.py 	Runtime tests, charts, correctness evidence
test_courier.py 	12 unit tests
visualize.py, make_screenshots.py 	Route map and output screenshots
datasets/ 	small_* (12 parcels, 10 locations) and large_* (200 parcels, 60 locations)
results/, screenshots/ 	Charts, route maps, output screenshots
Run (Python 3.9+; only matplotlib and Pillow are needed for charts/screenshots)

pip install matplotlib pillow
python main.py                              # small dataset, 25 kg van
python main.py --dataset large              # large dataset, 40 kg van
python main.py --plot route.png             # also save a route map
python test_courier.py -v                   # correctness tests
python benchmark.py                         # runtime charts -> results/
python make_screenshots.py                  # regenerate screenshots

Custom data: python main.py --parcels my.csv --graph my.json --capacity 40 (CSV columns: parcel_id,destination,weight_kg,value,deadline_hrs,priority; graph JSON: nodes[{id,name,x,y}], edges[{u,v,w}]; node 0 is the depot.)

"""
Correctness tests for the Mini-Courier Planner  (run: python test_courier.py -v)
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)
"""
import os
import random
import unittest

from data_utils import Parcel, generate_graph, generate_parcels, load_graph, load_parcels
from knapsack import knapsack_bruteforce, knapsack_dp, knapsack_greedy
from planner import plan_trip
from routing import (bellman_ford, brute_force_tsp, dijkstra, distance_matrix,
                     nearest_neighbor_tsp, reconstruct_path, route_length)
from sorting import insertion_sort, merge_sort, parcel_sort_key

HERE = os.path.dirname(os.path.abspath(__file__))


class TestSorting(unittest.TestCase):
    def test_matches_builtin(self):
        for seed in range(5):
            data = generate_parcels(300, 20, seed)
            self.assertEqual(merge_sort(data, parcel_sort_key), sorted(data, key=parcel_sort_key))
            self.assertEqual(insertion_sort(data, parcel_sort_key), sorted(data, key=parcel_sort_key))

    def test_stable_and_edge_cases(self):
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])
        pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        self.assertEqual(merge_sort(pairs, key=lambda x: x[0]), [(0, "b"), (0, "d"), (1, "a"), (1, "c")])

    def test_deadline_then_priority(self):
        ps = [Parcel("A", 1, 1, 1, 5, 1), Parcel("B", 1, 1, 1, 5, 4), Parcel("C", 1, 1, 1, 2, 1)]
        self.assertEqual([p.parcel_id for p in merge_sort(ps, parcel_sort_key)], ["C", "B", "A"])


class TestKnapsack(unittest.TestCase):
    def test_dp_equals_bruteforce(self):
        rng = random.Random(3)
        for _ in range(40):
            parcels = generate_parcels(rng.randint(1, 12), 10, rng.randint(0, 999))
            cap = rng.randint(5, 50)
            best, chosen, _ = knapsack_dp(parcels, cap)
            self.assertEqual(best, knapsack_bruteforce(parcels, cap))
            self.assertLessEqual(sum(p.weight for p in chosen), cap)
            self.assertEqual(best, sum(p.effective_value for p in chosen))

    def test_dp_at_least_greedy(self):
        for seed in range(20):
            parcels = generate_parcels(25, 10, seed)
            self.assertGreaterEqual(knapsack_dp(parcels, 40)[0], knapsack_greedy(parcels, 40)[0])

    def test_edge_cases(self):
        self.assertEqual(knapsack_dp([], 10)[0], 0)
        self.assertEqual(knapsack_dp(generate_parcels(5, 5, 1), 0)[0], 0)


class TestGraph(unittest.TestCase):
    def test_dijkstra_equals_bellman_ford(self):
        g = generate_graph(150, seed=5)
        for src in (0, 17, 99):
            d, _ = dijkstra(g, src)
            bf = bellman_ford(g, src)
            for node in g.adj:
                self.assertAlmostEqual(d[node], bf[node], places=6)

    def test_path_cost_matches_distance(self):
        g = generate_graph(80, seed=2)
        d, prev = dijkstra(g, 0)
        for t in (5, 33, 79):
            path = reconstruct_path(prev, 0, t)
            cost = sum(dict(g.adj[a])[b] for a, b in zip(path, path[1:]))
            self.assertAlmostEqual(cost, d[t], places=6)

    def test_early_exit_gives_same_answers(self):
        g = generate_graph(120, seed=9)
        full, _ = dijkstra(g, 0)
        part, _ = dijkstra(g, 0, targets={10, 50, 90})
        for t in (10, 50, 90):
            self.assertAlmostEqual(full[t], part[t], places=6)


class TestTSP(unittest.TestCase):
    def test_valid_tour_and_never_better_than_optimal(self):
        for seed in range(15):
            g = generate_graph(40, seed=seed)
            stops = [0] + random.Random(seed).sample(range(1, 40), 7)
            m, _ = distance_matrix(g, stops)
            route, length = nearest_neighbor_tsp(0, stops[1:], m)
            self.assertEqual(route[0], 0)
            self.assertEqual(route[-1], 0)
            self.assertEqual(sorted(route[:-1]), sorted(stops))
            self.assertAlmostEqual(length, route_length(route, m), places=6)
            _, opt = brute_force_tsp(0, stops, m)
            self.assertGreaterEqual(length, opt - 1e-9)


class TestPipeline(unittest.TestCase):
    def test_small_dataset(self):
        parcels = load_parcels(os.path.join(HERE, "datasets", "small_parcels.csv"))
        graph = load_graph(os.path.join(HERE, "datasets", "small_graph.json"))
        plan = plan_trip(parcels, graph, 25)
        self.assertLessEqual(plan.total_weight, 25)
        self.assertEqual(plan.best_value, knapsack_bruteforce(plan.sorted_parcels, 25))
        self.assertEqual({p.destination for p in plan.selected}, set(plan.route[1:-1]))
        self.assertEqual(plan.full_path[0], 0)
        self.assertEqual(plan.full_path[-1], 0)

    def test_large_dataset(self):
        parcels = load_parcels(os.path.join(HERE, "datasets", "large_parcels.csv"))
        graph = load_graph(os.path.join(HERE, "datasets", "large_graph.json"))
        plan = plan_trip(parcels, graph, 40)
        self.assertLessEqual(plan.total_weight, 40)
        self.assertEqual(len(plan.selected) + len(plan.leftover), 200)


if __name__ == "__main__":
    unittest.main()

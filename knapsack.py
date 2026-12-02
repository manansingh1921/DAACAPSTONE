"""
Mini-Courier Planner - 0/1 knapsack (box filling)
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)

Each parcel is an item: weight = parcel weight (kg), profit = parcel.effective_value.
The van capacity is the knapsack capacity. A parcel is either loaded or not (0/1).

Recurrence (i = first i parcels, w = capacity left):
    dp[i][w] = dp[i-1][w]                                   if weight_i > w
             = max(dp[i-1][w], dp[i-1][w - weight_i] + value_i)   otherwise
Time O(n*C), space O(n*C) (the full table is kept so the packing can be traced back
and shown as evidence).
"""


def knapsack_dp(parcels, capacity):
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = parcels[i - 1].weight, parcels[i - 1].effective_value
        prev, row = dp[i - 1], dp[i]
        for w in range(capacity + 1):
            row[w] = prev[w]
            if wt <= w and prev[w - wt] + val > row[w]:
                row[w] = prev[w - wt] + val

    # Trace back. If dp[i][w] == dp[i-1][w] parcel i was NOT needed, so when two
    # packings tie, the parcels that come earlier in the sorted (urgent) order win.
    chosen, w = [], capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(parcels[i - 1])
            w -= parcels[i - 1].weight
    chosen.reverse()
    return dp[n][capacity], chosen, dp


def knapsack_greedy(parcels, capacity):
    """Value-per-kg greedy heuristic (not optimal) - used to show why DP is needed."""
    total_w = total_v = 0
    chosen = []
    for p in sorted(parcels, key=lambda p: p.effective_value / p.weight, reverse=True):
        if total_w + p.weight <= capacity:
            chosen.append(p)
            total_w += p.weight
            total_v += p.effective_value
    return total_v, chosen


def knapsack_bruteforce(parcels, capacity):
    """Exhaustive O(2^n) search - only for verifying the DP on small inputs."""
    best = 0

    def go(i, w_left, value):
        nonlocal best
        if value > best:
            best = value
        for k in range(i, len(parcels)):
            p = parcels[k]
            if p.weight <= w_left:
                go(k + 1, w_left - p.weight, value + p.effective_value)

    go(0, capacity, 0)
    return best

"""
Mini-Courier Planner - sorting module
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)

merge_sort     : O(n log n) worst case, stable  -> used by the planner
insertion_sort : O(n^2)                          -> only used as a baseline in benchmarks
"""


def parcel_sort_key(p):
    """Earliest deadline first; ties -> higher priority first; then parcel id."""
    return (p.deadline, -p.priority, p.parcel_id)


def _merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:        # '<=' keeps equal keys in original order (stable)
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def _merge_sort_pairs(pairs):
    if len(pairs) <= 1:
        return pairs
    mid = len(pairs) // 2
    return _merge(_merge_sort_pairs(pairs[:mid]), _merge_sort_pairs(pairs[mid:]))


def merge_sort(items, key=lambda x: x):
    """Return a new sorted list. Keys are computed once per item (decorate-sort-undecorate)."""
    pairs = [(key(x), x) for x in items]
    return [x for _, x in _merge_sort_pairs(pairs)]


def insertion_sort(items, key=lambda x: x):
    """Baseline O(n^2) sort, kept for the runtime comparison only."""
    pairs = [(key(x), x) for x in items]
    for i in range(1, len(pairs)):
        cur = pairs[i]
        j = i - 1
        while j >= 0 and pairs[j][0] > cur[0]:
            pairs[j + 1] = pairs[j]
            j -= 1
        pairs[j + 1] = cur
    return [x for _, x in pairs]

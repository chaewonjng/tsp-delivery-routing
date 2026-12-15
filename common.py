"""
================================================================
File    : common.py
Purpose : Shared helpers used by every algorithm and experiment
                   (data loading, distances, tour length, gap to optimum, timing).
Author  : Chaewon Jeong (PM). Treat as read-only: all results depend on it.
Usage   : import from other modules, e.g.
           from common import load_instance, tour_length, gap_percent

           coords, dist = load_instance("berlin52")   # load data
           length = tour_length(tour, dist)           # tour length
           gap = gap_percent(length, OPTIMA["berlin52"])  # % above the optimum
================================================================

[Convention] How a tour is represented
- A tour is a list of city indices (0 .. n-1) in visiting order, of length n.
- The closing edge from the last city back to the first is always included
    (the start city is NOT repeated at the end).
    e.g. [0, 3, 1, 2]  ==  0 -> 3 -> 1 -> 2 -> 0
"""
import math
import os
import time

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Official TSPLIB optimal tour lengths (ground truth for the gap)
OPTIMA = {
    "burma14": 3323,
    "berlin52": 7542,
    "kroA100": 21282,
    "ch150": 6528,
    "a280": 2579,
}


# ----------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------
def load_instance(name):
    """
    Reads a TSPLIB .tsp file from data/ and returns (coords, dist).
        coords : [(x, y), ...]          length n (used for plotting)
        dist   : n x n integer matrix    dist[i][j] = distance i -> j
    Distances follow the official TSPLIB rules (EUC_2D rounded, GEO great-circle),
    so results compare exactly with the values in OPTIMA.
    """
    path = os.path.join(DATA_DIR, name + ".tsp")
    coords, edge_type, reading = [], None, False
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line == "EOF":
                continue
            if line.startswith("EDGE_WEIGHT_TYPE"):
                edge_type = line.split(":")[1].strip()
            elif line.startswith("NODE_COORD_SECTION"):
                reading = True
            elif reading:
                _, x, y = line.split()[:3]
                coords.append((float(x), float(y)))

    if edge_type == "EUC_2D":
        dist_fn = _euc_2d
    elif edge_type == "GEO":
        dist_fn = _geo
    else:
        raise ValueError(f"Unsupported EDGE_WEIGHT_TYPE: {edge_type}")

    n = len(coords)
    dist = [[0 if i == j else dist_fn(coords[i], coords[j]) for j in range(n)]
            for i in range(n)]
    return coords, dist


def _euc_2d(a, b):
    return int(math.hypot(a[0] - b[0], a[1] - b[1]) + 0.5)


def _geo_rad(v):
    deg = int(v)
    minutes = v - deg
    return math.pi * (deg + 5.0 * minutes / 3.0) / 180.0


def _geo(a, b):
    # GEO formula exactly as in the TSPLIB documentation (x = latitude, y = longitude)
    R = 6378.388
    lat_a, lon_a = _geo_rad(a[0]), _geo_rad(a[1])
    lat_b, lon_b = _geo_rad(b[0]), _geo_rad(b[1])
    q1 = math.cos(lon_a - lon_b)
    q2 = math.cos(lat_a - lat_b)
    q3 = math.cos(lat_a + lat_b)
    return int(R * math.acos(0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)) + 1.0)


def sub_instance(dist, k):
    """Distance matrix of the first k cities only (used by Experiment 1 to grow n)"""
    return [row[:k] for row in dist[:k]]


# ----------------------------------------------------------------------
# Tour helpers
# ----------------------------------------------------------------------
def tour_length(tour, dist):
    """Total length of the closed tour (including the last -> first edge)"""
    return sum(dist[tour[i - 1]][tour[i]] for i in range(len(tour)))


def is_valid_tour(tour, n):
    """True if every city is visited exactly once"""
    return len(tour) == n and sorted(tour) == list(range(n))


def gap_percent(length, optimum):
    """Percentage by which `length` exceeds the optimum"""
    return 100.0 * (length - optimum) / optimum


class Timer:
    """with Timer() as t: ...  After the block, t.elapsed holds the elapsed seconds"""

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.elapsed = time.perf_counter() - self.start

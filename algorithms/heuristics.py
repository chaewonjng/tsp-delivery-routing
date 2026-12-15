"""
================================================================
File    : algorithms/heuristics.py
Purpose : Two simple heuristics plus the 2-opt move shared by several algorithms.
                      - Nearest Neighbor (greedy, naive heuristic; start tour for every metaheuristic)
                      - 2-opt local search (baseline that gets stuck in a local optimum)
                      - 2-opt move helpers (shared by SA and Tabu)
Author  : Chaewon Jeong (PM)
Usage   : from algorithms.heuristics import nearest_neighbor, two_opt
           tour, length = nearest_neighbor(dist)
           tour, length = two_opt(dist, tour)
================================================================

What is a 2-opt move?
        Reverse the segment tour[i+1 .. j].
    ... a -> b ... c -> e ...   ==>   ... a -> c ... b -> e ...
        (Removes edges a-b and c-e and reconnects as a-c and b-e, which untangles a crossing.)
"""
from common import tour_length


# ----------------------------------------------------------------------
# 2-opt move (shared by SA and Tabu)
# ----------------------------------------------------------------------
def two_opt_delta(tour, dist, i, j):
    """Change in length if tour[i+1..j] is reversed (negative = shorter). O(1)"""
    n = len(tour)
    a, b = tour[i], tour[i + 1]
    c, e = tour[j], tour[(j + 1) % n]
    return dist[a][c] + dist[b][e] - dist[a][b] - dist[c][e]


def apply_two_opt(tour, i, j):
    """Reverse tour[i+1..j] in place"""
    tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])


def valid_move(n, i, j):
    """Exclude moves on adjacent edges, which do not change the tour"""
    return 0 <= i < j < n and j - i >= 2 and not (i == 0 and j == n - 1)


# ----------------------------------------------------------------------
# Nearest Neighbor (Greedy)
# ----------------------------------------------------------------------
def nearest_neighbor(dist, start=0):
    """Always move to the closest unvisited city. O(n^2)"""
    n = len(dist)
    unvisited = set(range(n))
    unvisited.remove(start)
    tour = [start]
    while unvisited:
        cur = tour[-1]
        nxt = min(unvisited, key=lambda c: dist[cur][c])
        unvisited.remove(nxt)
        tour.append(nxt)
    return tour, tour_length(tour, dist)


# ----------------------------------------------------------------------
# 2-opt Local Search
# ----------------------------------------------------------------------
def two_opt(dist, init_tour):
    """
    Repeat until no improving 2-opt move exists (first improvement).
    Worsening moves are never accepted, so it stops at a local optimum.
    """
    tour = list(init_tour)
    n = len(tour)
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if not valid_move(n, i, j):
                    continue
                if two_opt_delta(tour, dist, i, j) < 0:
                    apply_two_opt(tour, i, j)
                    improved = True
    return tour, tour_length(tour, dist)

"""
================================================================
File    : algorithms/exact.py
Purpose : Two exact algorithms that always return an optimal tour.
           - Brute Force   (naive, O(n!))
           - Held-Karp DP  (sophisticated, O(n^2 * 2^n))
Author  : Hyojin Lim
Usage   : from algorithms.exact import brute_force, held_karp
                   Verified with:  python check.py exact
================================================================

[Interface] Both functions follow the same contract (used by the experiment scripts)
    input  : dist   n x n distance matrix (from common.load_instance)
    output : (tour, length)
                    tour   = list of length n starting at city 0   e.g. [0, 4, 2, 1, 3]
                    length = equal to common.tour_length(tour, dist)
"""
from array import array
from itertools import permutations

from common import tour_length


def brute_force(dist):
    """
    Finds the optimal tour by checking every ordering.
    - City 0 is fixed, so only the (n-1)! orderings of the rest are checked.
    - Uses itertools.permutations.
    - Only practical up to about n = 11 (the point of Experiment 1).
    """
    n = len(dist)
    if n == 0:
        return [], 0
    if n == 1:
        return [0], tour_length([0], dist)

    best_tour = None
    best_length = float("inf")
    # Fix city 0 to remove equivalent rotations of the same cycle.
    for order in permutations(range(1, n)):
        tour = (0,) + order
        length = tour_length(tour, dist)
        if length < best_length:
            best_tour = list(tour)
            best_length = length

    return best_tour, best_length


def held_karp(dist):
    """
    Held-Karp dynamic programming, O(n^2 * 2^n)
    - dp[(S, j)] = shortest path that starts at city 0, visits every city in S and ends at j
    - The set S is encoded as a bitmask (int).
    - Parent pointers are stored so the tour itself can be reconstructed.
    - Sanity check: on the full burma14, length == 3323
    """
    n = len(dist)
    if n == 0:
        return [], 0
    if n == 1:
        return [0], tour_length([0], dist)

    # The non-start cities use bit positions 0..n-2. Compact numeric arrays
    # keep the O(n * 2^n) state table practical around the project's n=20 cap.
    m = n - 1
    state_count = (1 << m) * m
    dp = array("d", [float("inf")]) * state_count
    parent = array("i", [-2]) * state_count

    # dp[mask, j] is the shortest path from 0 through mask, ending at city j+1.
    for j in range(m):
        bit = 1 << j
        index = bit * m + j
        dp[index] = dist[0][j + 1]
        parent[index] = -1

    full_mask = (1 << m) - 1
    for mask in range(1, full_mask + 1):
        remaining_ends = mask
        while remaining_ends:
            end_bit = remaining_ends & -remaining_ends
            remaining_ends ^= end_bit
            j = end_bit.bit_length() - 1
            previous_mask = mask ^ end_bit
            if previous_mask == 0:
                continue

            previous_cities = previous_mask
            best_cost = float("inf")
            best_previous = -1
            while previous_cities:
                previous_bit = previous_cities & -previous_cities
                previous_cities ^= previous_bit
                k = previous_bit.bit_length() - 1
                candidate = dp[previous_mask * m + k] + dist[k + 1][j + 1]
                if candidate < best_cost:
                    best_cost = candidate
                    best_previous = k

            state_index = mask * m + j
            dp[state_index] = best_cost
            parent[state_index] = best_previous

    # Close the cycle and select the best final city.
    best_length = float("inf")
    last_city = -1
    for j in range(m):
        candidate = dp[full_mask * m + j] + dist[j + 1][0]
        if candidate < best_length:
            best_length = candidate
            last_city = j

    # Follow parent pointers backwards, then reverse the path after city 0.
    reverse_path = []
    mask = full_mask
    j = last_city
    while j >= 0:
        reverse_path.append(j + 1)
        state_index = mask * m + j
        previous = parent[state_index]
        mask ^= 1 << j
        j = previous

    tour = [0] + list(reversed(reverse_path))
    return tour, tour_length(tour, dist)

"""
================================================================
File    : algorithms/sa.py
Purpose : Simulated Annealing (SA), the main algorithm of this project.
                   Accepts worse tours with probability e^(-delta/T) to escape local optima.
Author  : Chaewon Jeong (PM); parameters tuned.
Usage   : from algorithms.sa import simulated_annealing
           tour, length, history = simulated_annealing(dist, nn_tour, time_limit=5, seed=0)
================================================================

[Interface] Shared by every metaheuristic (Tabu, GA and ACO use the same contract)
    input  : dist, init_tour (Nearest Neighbor tour), time_limit (seconds), seed
    output : (best_tour, best_length, history)
                    history = [(elapsed_seconds, best_length_so_far), ...]
                                        one entry each time the best improves (used for convergence plots)
"""
import math
import random
import time

from common import tour_length
from algorithms.heuristics import apply_two_opt


def simulated_annealing(dist, init_tour, time_limit, seed,
                        cool_frac=1.0, t_ratio=1e-3, epoch_factor=10, t0_factor=1.0,
                        trace=None, snapshots=None):
    """
    Cooling schedule (time-based geometric cooling):
        T(t) = T0 * t_ratio ** min(t / (cool_frac * time_limit), 1)
        -> Cooling follows elapsed time, not iteration count, so the temperature
              curve has the same shape within time_limit regardless of machine speed.

    cool_frac    : cooling speed: cool from T0 to T0*t_ratio over cool_frac * time_limit.
                                  1.0 = fully cooled exactly at the end (default)
                                  0.1 = quench in the first 10% -> afterwards it gets stuck like 2-opt
                                  3.0 = too slow -> still hot when time runs out
    t_ratio      : final temperature / initial temperature
    epoch_factor : moves tried per temperature step = epoch_factor * n
    t0_factor    : initial temperature T0 = t0_factor * (mean edge length of the start tour)
                                  -> a move that adds one edge length is accepted with ~37% (e^-1) at first
    trace        : if a list is given, records (time, current length, best length, T) per epoch
                                  (for the Experiment 3 plots)
    snapshots    : if a list is given, records (time, copy of current tour, current length, best length, T) per epoch
                                  (for animate_sa.py only; copying tours is slow, so experiments do not use it)
    """
    rng = random.Random(seed)
    n = len(init_tour)
    tour = list(init_tour)
    cur_len = tour_length(tour, dist)
    best_tour, best_len = list(tour), cur_len

    start = time.perf_counter()
    history = [(0.0, best_len)]

    def random_move():
        while True:
            i, j = sorted(rng.sample(range(n), 2))
            if j - i >= 2 and not (i == 0 and j == n - 1):
                return i, j

    def delta_of(i, j):
        a, b, c, e = tour[i], tour[i + 1], tour[j], tour[(j + 1) % n]
        return dist[a][c] + dist[b][e] - dist[a][b] - dist[c][e]

    T0 = t0_factor * cur_len / n         # initial temperature = mean edge length
    cool_time = cool_frac * time_limit
    epoch_len = epoch_factor * n

    # ---- main loop ----
    while True:
        elapsed = time.perf_counter() - start
        if elapsed >= time_limit:
            break
        T = T0 * t_ratio ** min(elapsed / cool_time, 1.0)   # cooling
        for _ in range(epoch_len):
            i, j = random_move()
            delta = delta_of(i, j)
            # The core rule: always accept improvements; accept worse moves with probability exp(-delta/T)
            if delta < 0 or rng.random() < math.exp(-delta / T):
                apply_two_opt(tour, i, j)
                cur_len += delta
                if cur_len < best_len:
                    best_len, best_tour = cur_len, list(tour)
                    history.append((time.perf_counter() - start, best_len))

        if trace is not None:
            trace.append((time.perf_counter() - start, cur_len, best_len, T))
        if snapshots is not None:
            snapshots.append((time.perf_counter() - start, list(tour), cur_len, best_len, T))

    return best_tour, best_len, history

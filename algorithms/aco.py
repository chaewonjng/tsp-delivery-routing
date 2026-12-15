"""
================================================================
File    : algorithms/aco.py
Purpose : Ant Colony Optimization (ACO), a metaheuristic compared against SA.
                   Ants build tours guided by pheromone; edges of short tours receive more pheromone.
Author  : Hyojin Lim
Usage   : from algorithms.aco import ant_colony

                   Verified with:  python check.py aco
                   Final parameters are listed in the function docstring.
================================================================

[Interface] Same contract as simulated_annealing in algorithms/sa.py
    input  : dist, init_tour (Nearest Neighbor tour = common start for all algorithms),
                    time_limit (seconds), seed
    output : (best_tour, best_length, history)
                    history = [(elapsed_seconds, best_length), ...]   appended whenever best improves
                    -> starts as history = [(0.0, tour_length(init_tour, dist))]

[Fairness rules]
    - Run for time_limit seconds, not for a fixed number of iterations:
      start = time.perf_counter()
      while time.perf_counter() - start < time_limit: ...
    - Use a single rng = random.Random(seed) for all randomness (never call random.random()).
    - The result is never worse than init_tour (best starts as init_tour).
"""
import math
import random
import time

from common import tour_length  # noqa: F401
from algorithms.heuristics import two_opt


def ant_colony(dist, init_tour, time_limit, seed, n_ants=20):
    """
    Each ant picks the next city with probability proportional to (pheromone ^ alpha) * (1/distance ^ beta).
    After each round, pheromone partly evaporates and edges of short tours receive new pheromone.
    - The length of init_tour sets the initial pheromone level.
    - Note: building one tour is slow in Python, so on large instances (a280)
              few iterations fit in the time budget, which is itself part of the analysis.
    - Parameters: n_ants=20, alpha=1.0, beta=3.0, evaporation=0.20,
                     deposit_scale=1.0, elite reinforcement weight=1.0
    - 2-opt local search is applied to the best ant's tour in each iteration (ACO + 2-opt).
    """
    n = len(dist)
    if n == 0:
        return [], 0, [(0.0, 0)]

    rng = random.Random(seed)
    best_tour = list(init_tour)
    best_length = tour_length(best_tour, dist)
    history = [(0.0, best_length)]
    if n <= 2 or time_limit <= 0:
        return best_tour, best_length, history

    # A modestly greedy choice gives useful tours while pheromone still lets
    # the colony explore alternatives. These values are the parameters reported
    # for the project experiment.
    alpha = 1.0
    beta = 3.0
    evaporation = 0.20
    deposit_scale = 1.0

    # Use the NN seed to set a sensible pheromone scale and mildly encourage its
    # edges at startup. Pheromone is symmetric because the input is an undirected
    # distance matrix.
    tau0 = 1.0 / (n * max(best_length, 1e-12))
    pheromone = [[tau0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        pheromone[i][i] = 0.0
    for i in range(n):
        a, b = best_tour[i - 1], best_tour[i]
        pheromone[a][b] += tau0
        pheromone[b][a] += tau0

    # Precompute inverse-distance visibility; duplicate-coordinate edges are
    # handled with a finite large preference rather than division by zero.
    visibility = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                visibility[i][j] = 1.0 / max(float(dist[i][j]), 1e-12)

    start = time.perf_counter()

    def construct_tour():
        tour = [0]
        unvisited = set(range(1, n))
        while unvisited:
            current = tour[-1]
            candidates = list(unvisited)
            weights = []
            for city in candidates:
                trail = max(pheromone[current][city], 1e-300)
                eta = max(visibility[current][city], 1e-300)
                # Compute in log-space to avoid overflow for zero-length edges.
                log_weight = alpha * math.log(trail) + beta * math.log(eta)
                weights.append(log_weight)
            max_log = max(weights)
            scaled = [math.exp(weight - max_log) for weight in weights]
            threshold = rng.random() * sum(scaled)
            cumulative = 0.0
            selected = candidates[-1]
            for city, weight in zip(candidates, scaled):
                cumulative += weight
                if cumulative >= threshold:
                    selected = city
                    break
            tour.append(selected)
            unvisited.remove(selected)
        return tour

    while time.perf_counter() - start < time_limit:
        iteration_tours = []
        iteration_best = None

        for _ in range(n_ants):
            tour = construct_tour()
            length = tour_length(tour, dist)
            iteration_tours.append((tour, length))
            if iteration_best is None or length < iteration_best[1]:
                iteration_best = (tour, length)
            if length < best_length:
                best_tour = list(tour)
                best_length = length
                history.append((time.perf_counter() - start, best_length))
            # Avoid beginning another full tour after the allotted time.
            if time.perf_counter() - start >= time_limit:
                break

        # Evaporate, then reinforce each completed tour in this iteration.
        for i in range(n):
            for j in range(i + 1, n):
                pheromone[i][j] *= (1.0 - evaporation)
                pheromone[j][i] = pheromone[i][j]

        for tour, length in iteration_tours:
            deposit = deposit_scale / max(float(length), 1e-12)
            for i in range(n):
                a, b = tour[i - 1], tour[i]
                pheromone[a][b] += deposit
                pheromone[b][a] += deposit

        # Refine this iteration's best ant tour and reward the refined route.
        if iteration_best is not None:
            local_tour, local_length = two_opt(dist, iteration_best[0])
            iteration_best = (local_tour, local_length)
            if local_length < best_length:
                best_tour = list(local_tour)
                best_length = local_length
                history.append((time.perf_counter() - start, best_length))

        # A small elite reinforcement helps preserve the best route found while
        # keeping the ordinary ant tours as the main source of exploration.
        if iteration_best is not None:
            tour, length = iteration_best
            elite_deposit = deposit_scale / max(float(length), 1e-12)
            for i in range(n):
                a, b = tour[i - 1], tour[i]
                pheromone[a][b] += elite_deposit
                pheromone[b][a] += elite_deposit

        # Bound trails to keep roulette weights numerically well behaved.
        upper_bound = max(tau0 * 1e6, 1e-12)
        for i in range(n):
            for j in range(i + 1, n):
                value = min(max(pheromone[i][j], 1e-12), upper_bound)
                pheromone[i][j] = value
                pheromone[j][i] = value

    return best_tour, best_length, history

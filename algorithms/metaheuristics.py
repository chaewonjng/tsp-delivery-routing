"""
================================================================
File    : algorithms/metaheuristics.py
Purpose : Two metaheuristics compared against SA.
                      - Tabu Search        (memory-based: recently changed edges are temporarily forbidden)
                      - Genetic Algorithm  (population-based: crossover and mutation of many tours)
                   (ACO is in algorithms/aco.py)
Author  : Hyeonbin Kim
Usage   : from algorithms.metaheuristics import tabu_search, genetic_algorithm

                   Verified with:  python check.py meta
                   Final parameters are documented in each function's docstring.
================================================================

[Interface] Same contract as simulated_annealing in algorithms/sa.py
    input  : dist, init_tour (Nearest Neighbor tour = common start for all algorithms),
                    time_limit (seconds), seed
    output : (best_tour, best_length, history)
                    history = [(elapsed_seconds, best_length), ...]   appended whenever best improves

[Fairness rules]
    - Run for time_limit seconds, not for a fixed number of iterations:
      start = time.perf_counter()
      while time.perf_counter() - start < time_limit: ...
    - Use a single rng = random.Random(seed) for all randomness (never call random.random()).
        -> the same seed gives the same sequence of random choices.
    - Tabu uses the same 2-opt move as SA:
      from algorithms.heuristics import two_opt_delta, apply_two_opt, valid_move
"""
import random  # noqa: F401
import time  # noqa: F401

from common import tour_length  # noqa: F401
from algorithms.heuristics import two_opt_delta, apply_two_opt, valid_move  # noqa: F401


def tabu_search(dist, init_tour, time_limit, seed, tenure=None, n_candidates=None):
    """
    At each iteration, pick the best non-tabu move among the 2-opt candidates,
    even if it makes the tour longer (this is how it escapes local optima).
    - Edges that were just changed are added to the tabu list for `tenure` iterations.
    - Aspiration: a tabu move is allowed if it beats the best tour found so far.
    - Checking every (i, j) is slow for large n, so a random sample of candidates is used.
    - Default tenure on the order of n // 10.

    [Implementation notes]
    tabu attribute : the edges (a,b), (c,e) REMOVED by a move.
                                  Re-adding such an edge within `tenure` iterations is forbidden -> prevents cycling back
    candidates     : all 2-opt neighbours if there are at most n_candidates, otherwise n_candidates random ones
    parameters     : tenure = max(10, n // 10),  n_candidates = 10 * n  (chosen after tests on berlin52/kroA100/a280)
    """
    rng = random.Random(seed)
    n = len(init_tour)
    tour = list(init_tour)
    cur_len = tour_length(tour, dist)
    best_tour, best_len = list(tour), cur_len

    start = time.perf_counter()
    history = [(0.0, best_len)]
    if n < 4:                      # too small for any 2-opt move
        return best_tour, best_len, history

    if tenure is None:
        tenure = max(10, n // 10)
    if n_candidates is None:
        n_candidates = 10 * n

    all_moves = [(i, j) for i in range(n - 1) for j in range(i + 2, n) if valid_move(n, i, j)]
    use_all = len(all_moves) <= n_candidates

    def edge(u, v):
        return (u, v) if u < v else (v, u)

    tabu = {}                      # edge -> tabu until this iteration
    it = 0
    while time.perf_counter() - start < time_limit:
        it += 1
        cands = all_moves if use_all else [all_moves[rng.randrange(len(all_moves))]
                                           for _ in range(n_candidates)]
        best_move, best_delta = None, None
        for i, j in cands:
            delta = two_opt_delta(tour, dist, i, j)
            if best_delta is not None and delta >= best_delta:
                continue
            a, b, c, e = tour[i], tour[i + 1], tour[j], tour[(j + 1) % n]
            is_tabu = (tabu.get(edge(a, c), 0) >= it) or (tabu.get(edge(b, e), 0) >= it)
            if is_tabu and cur_len + delta >= best_len:   # aspiration not met -> skip
                continue
            best_move, best_delta = (i, j), delta
        if best_move is None:      # every candidate is tabu
            continue

        i, j = best_move
        a, b, c, e = tour[i], tour[i + 1], tour[j], tour[(j + 1) % n]
        tabu[edge(a, b)] = it + tenure     # removed edges cannot be re-added for `tenure` iterations
        tabu[edge(c, e)] = it + tenure
        apply_two_opt(tour, i, j)
        cur_len += best_delta
        if cur_len < best_len:
            best_len, best_tour = cur_len, list(tour)
            history.append((time.perf_counter() - start, best_len))

    return best_tour, best_len, history


def genetic_algorithm(dist, init_tour, time_limit, seed, pop_size=50,
                      mutation_rate=0.2, tournament_k=3, n_elite=2):
    """
    Evolves a population of tours with crossover (OX) and mutation (inversion).
    - init_tour is one individual; the rest of the population is random tours.
    - Deliberately implemented WITHOUT local search, as in the proposal pilot
        (its weaker performance is itself a finding; see experiments/ga_local_search.py).

    [Implementation notes]
    selection : tournament selection (k = 3)
    crossover : Order Crossover (OX)
    mutation  : inversion (reverse a segment), probability mutation_rate = 0.2
    elitism   : the top n_elite = 2 survive unchanged (best never worsens -> result <= NN)
    parameters: pop_size = 50, mutation_rate = 0.2, tournament_k = 3, n_elite = 2
    """
    rng = random.Random(seed)
    n = len(init_tour)
    start = time.perf_counter()

    pop = [list(init_tour)]
    for _ in range(pop_size - 1):
        t = list(range(n))
        rng.shuffle(t)
        pop.append(t)
    fit = [tour_length(t, dist) for t in pop]

    b = min(range(pop_size), key=lambda k: fit[k])
    best_tour, best_len = list(pop[b]), fit[b]
    history = [(0.0, best_len)]
    if n < 4:
        return best_tour, best_len, history

    def tournament():
        idx = min((rng.randrange(pop_size) for _ in range(tournament_k)), key=lambda k: fit[k])
        return pop[idx]

    def order_crossover(p1, p2):
        i, j = sorted(rng.sample(range(n), 2))
        child = [-1] * n
        child[i:j + 1] = p1[i:j + 1]
        used = set(p1[i:j + 1])
        pos = (j + 1) % n
        for k in range(n):                       # fill the gaps by scanning p2 from j+1 onwards
            city = p2[(j + 1 + k) % n]
            if city not in used:
                child[pos] = city
                pos = (pos + 1) % n
        return child

    while time.perf_counter() - start < time_limit:
        order = sorted(range(pop_size), key=lambda k: fit[k])
        new_pop = [list(pop[k]) for k in order[:n_elite]]
        new_fit = [fit[k] for k in order[:n_elite]]
        while len(new_pop) < pop_size:
            child = order_crossover(tournament(), tournament())
            if rng.random() < mutation_rate:
                i, j = sorted(rng.sample(range(n), 2))
                child[i:j + 1] = reversed(child[i:j + 1])
            new_pop.append(child)
            new_fit.append(tour_length(child, dist))
        pop, fit = new_pop, new_fit

        b = min(range(pop_size), key=lambda k: fit[k])
        if fit[b] < best_len:
            best_len, best_tour = fit[b], list(pop[b])
            history.append((time.perf_counter() - start, best_len))

    return best_tour, best_len, history

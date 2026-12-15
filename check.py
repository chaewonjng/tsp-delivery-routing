"""
================================================================
File    : check.py
Purpose : Automated correctness checks for every algorithm implementation
                   (valid tour, correct length, finds known optima, respects the time limit, ...).
Author  : Chaewon Jeong (PM).
Usage   : run one of the following from the repository root:
                      python check.py exact   # Brute Force, Held-Karp
                      python check.py aco     # ACO
                      python check.py meta    # Tabu, GA
           python check.py heur    # PM: NN, 2-opt, SA
                      python check.py         # everything
                  The last line prints "All checks passed!" when everything is correct.
================================================================
"""
import sys

from common import OPTIMA, load_instance, sub_instance, tour_length, is_valid_tour, gap_percent, Timer
from algorithms.exact import brute_force, held_karp
from algorithms.heuristics import nearest_neighbor, two_opt
from algorithms.sa import simulated_annealing
from algorithms.metaheuristics import tabu_search, genetic_algorithm
from algorithms.aco import ant_colony

failures = 0


def report(ok, msg):
    global failures
    print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        failures += 1


def check_result(name, tour, length, dist):
    n = len(dist)
    report(is_valid_tour(tour, n), f"{name}: visits every city exactly once (n={n})")
    report(tour_length(tour, dist) == length,
           f"{name}: returned length({length}) == actual tour length({tour_length(tour, dist)})")


def check_exact():
    print("\n[Exact] brute_force / held_karp")
    _, berlin = load_instance("berlin52")
    small = sub_instance(berlin, 9)
    _, burma = load_instance("burma14")

    try:
        tour, length = brute_force(small)
        check_result("brute_force", tour, length, small)
        bf_len = length
    except NotImplementedError:
        report(False, "brute_force is not implemented yet")
        bf_len = None

    try:
        tour, length = held_karp(small)
        check_result("held_karp", tour, length, small)
        if bf_len is not None:
            report(length == bf_len, f"held_karp({length}) == brute_force({bf_len})  (first 9 cities of berlin52)")
        with Timer() as t:
            tour, length = held_karp(burma)
        check_result("held_karp(burma14)", tour, length, burma)
        report(length == OPTIMA["burma14"],
               f"held_karp(burma14) = {length}, optimum {OPTIMA['burma14']}  ({t.elapsed:.2f}s)")
    except NotImplementedError:
        report(False, "held_karp is not implemented yet")


def check_metaheuristic(name, fn, time_limit=2.0):
    _, dist = load_instance("berlin52")
    nn_tour, nn_len = nearest_neighbor(dist)
    try:
        tour, length, history = fn(dist, nn_tour, time_limit, seed=0)
    except NotImplementedError:
        report(False, f"{name}  is not implemented yet")
        return
    check_result(name, tour, length, dist)
    report(length <= nn_len, f"{name}: result({length}) <= start NN({nn_len})")
    report(isinstance(history, list) and len(history) > 0 and len(history[0]) == 2,
           f"{name}: history has the form [(time, best_length), ...]")
    if history:
        report(history[-1][1] == length, f"{name}: last history entry == final best")
        report(history[-1][0] <= time_limit * 1.2, f"{name}: time_limit({time_limit}s) is respected")
    print(f"        -> berlin52 gap {gap_percent(length, OPTIMA['berlin52']):.2f}%")


def check_meta():
    print("\n[Metaheuristic] Tabu / GA  (berlin52, 2 s each)")
    check_metaheuristic("tabu_search", tabu_search)
    check_metaheuristic("genetic_algorithm", genetic_algorithm)


def check_aco():
    print("\n[Metaheuristic] ACO  (berlin52, 2 s)")
    check_metaheuristic("ant_colony", ant_colony)


def check_heur():
    print("\n[Heuristic] NN / 2-opt / SA  (berlin52)")
    _, dist = load_instance("berlin52")
    tour, length = nearest_neighbor(dist)
    check_result("nearest_neighbor", tour, length, dist)
    nn_tour, nn_len = tour, length
    tour, length = two_opt(dist, nn_tour)
    check_result("two_opt", tour, length, dist)
    report(length <= nn_len, f"two_opt({length}) <= NN({nn_len})")
    check_metaheuristic("simulated_annealing", simulated_annealing)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("exact", "all"):
        check_exact()
    if which in ("aco", "all"):
        check_aco()
    if which in ("meta", "all"):
        check_meta()
    if which in ("heur", "all"):
        check_heur()
    print("\n" + ("All checks passed!" if failures == 0 else f"FAIL {failures} check(s) failed. See the messages above."))
    sys.exit(1 if failures else 0)

"""
Extra experiment (individual work, Chaewon Jeong):
Does adding local search to GA close the gap to SA / Tabu / ACO?

Exp 2 showed that the GA (no local search) was the weakest metaheuristic
(5.75% mean gap). Our hypothesis: the missing ingredient is local search,
not the population idea. We test it by running a minimal "memetic" GA:

  GA + 2-opt = the team's GA (same OX crossover, inversion mutation,
               tournament k=3, elitism 2, pop 50), plus ONE change:
               each generation, the best new child is improved with
               first-improvement 2-opt (stopped at the time limit).

Both variants start from the same NN tour, get the same time budget
as Exp 2, and run on the same seeds 0-9, so each seed is a paired comparison.

Usage (from the repository root):
    python experiments/ga_local_search.py            # full run (~9 min)
    python experiments/ga_local_search.py --quick    # smoke test
Output:
    results/extra_ga_2opt_raw.csv, results/extra_ga_2opt_summary.csv,
    results/extra_ga_2opt.png
"""
import argparse
import csv
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from common import load_instance, tour_length, gap_percent, OPTIMA  # noqa: E402
from algorithms.heuristics import (nearest_neighbor, two_opt_delta,  # noqa: E402
                                   apply_two_opt, valid_move)
from algorithms.metaheuristics import genetic_algorithm  # noqa: E402

INSTANCES = ["burma14", "berlin52", "kroA100", "ch150", "a280"]
TIME_BUDGET = {"burma14": 1, "berlin52": 3, "kroA100": 5, "ch150": 7, "a280": 10}
N_SEEDS = 10
RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def two_opt_until(tour, dist, deadline):
    """First-improvement 2-opt on `tour` (in place), stopped at `deadline`."""
    n = len(tour)
    improved = True
    while improved and time.perf_counter() < deadline:
        improved = False
        for i in range(n - 1):
            if time.perf_counter() >= deadline:
                break
            for j in range(i + 2, n):
                if valid_move(n, i, j) and two_opt_delta(tour, dist, i, j) < 0:
                    apply_two_opt(tour, i, j)
                    improved = True
    return tour


def ga_two_opt(dist, init_tour, time_limit, seed, pop_size=50,
               mutation_rate=0.2, tournament_k=3, n_elite=2):
    """Team GA with one addition: 2-opt on the best new child each generation."""
    rng = random.Random(seed)
    n = len(init_tour)
    start = time.perf_counter()
    deadline = start + time_limit

    pop = [list(init_tour)]
    for _ in range(pop_size - 1):
        t = list(range(n))
        rng.shuffle(t)
        pop.append(t)
    fit = [tour_length(t, dist) for t in pop]
    b = min(range(pop_size), key=lambda k: fit[k])
    best_tour, best_len = list(pop[b]), fit[b]
    if n < 4:
        return best_tour, best_len

    def tournament():
        idx = min((rng.randrange(pop_size) for _ in range(tournament_k)), key=lambda k: fit[k])
        return pop[idx]

    def order_crossover(p1, p2):
        i, j = sorted(rng.sample(range(n), 2))
        child = [-1] * n
        child[i:j + 1] = p1[i:j + 1]
        used = set(p1[i:j + 1])
        pos = (j + 1) % n
        for k in range(n):
            city = p2[(j + 1 + k) % n]
            if city not in used:
                child[pos] = city
                pos = (pos + 1) % n
        return child

    while time.perf_counter() < deadline:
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

        # --- the only change vs. the team GA: local search on the best child ---
        k = min(range(n_elite, pop_size), key=lambda q: new_fit[q])
        two_opt_until(new_pop[k], dist, deadline)
        new_fit[k] = tour_length(new_pop[k], dist)

        pop, fit = new_pop, new_fit
        b = min(range(pop_size), key=lambda q: fit[q])
        if fit[b] < best_len:
            best_len, best_tour = fit[b], list(pop[b])
    return best_tour, best_len


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    seeds = range(2 if args.quick else N_SEEDS)
    scale = 0.2 if args.quick else 1.0
    os.makedirs(RESULTS, exist_ok=True)

    rows = []
    for inst in INSTANCES:
        _, dist = load_instance(inst)
        nn_tour, _ = nearest_neighbor(dist)
        budget = TIME_BUDGET[inst] * scale
        for seed in seeds:
            for algo, fn in (("GA", genetic_algorithm), ("GA+2-opt", ga_two_opt)):
                out = fn(dist, nn_tour, budget, seed)
                length = out[1]
                rows.append({"instance": inst, "algo": algo, "seed": seed, "length": length,
                             "gap_pct": round(gap_percent(length, OPTIMA[inst]), 4)})
            print(inst, seed, rows[-2]["gap_pct"], rows[-1]["gap_pct"], flush=True)

    with open(os.path.join(RESULTS, "extra_ga_2opt_raw.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = []
    for inst in INSTANCES:
        g = {a: [r["gap_pct"] for r in rows if r["instance"] == inst and r["algo"] == a]
             for a in ("GA", "GA+2-opt")}
        wins = sum(b < a for a, b in zip(g["GA"], g["GA+2-opt"]))
        summary.append({"instance": inst,
                        "ga_mean": round(statistics.mean(g["GA"]), 2),
                        "ga_std": round(statistics.stdev(g["GA"]), 2) if len(g["GA"]) > 1 else 0,
                        "ga2opt_mean": round(statistics.mean(g["GA+2-opt"]), 2),
                        "ga2opt_std": round(statistics.stdev(g["GA+2-opt"]), 2) if len(g["GA"]) > 1 else 0,
                        "ga2opt_better_seeds": f"{wins}/{len(g['GA'])}"})
    with open(os.path.join(RESULTS, "extra_ga_2opt_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    for s in summary:
        print(s)

    fig, ax = plt.subplots(figsize=(7, 4))
    x = range(len(INSTANCES))
    ax.bar([i - 0.2 for i in x], [s["ga_mean"] for s in summary], 0.4,
           yerr=[s["ga_std"] for s in summary], label="GA (no local search)", color="#b0b0b0", capsize=3)
    ax.bar([i + 0.2 for i in x], [s["ga2opt_mean"] for s in summary], 0.4,
           yerr=[s["ga2opt_std"] for s in summary], label="GA + 2-opt (memetic)", color="#2a6fdb", capsize=3)
    ax.set_xticks(list(x))
    ax.set_xticklabels(INSTANCES)
    ax.set_ylabel("Gap to optimum (%)")
    ax.set_title("Extra experiment: adding 2-opt to GA (same budget, seeds 0-9)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "extra_ga_2opt.png"), dpi=150)


if __name__ == "__main__":
    main()

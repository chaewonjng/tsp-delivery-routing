"""
================================================================
File    : export_demo.py
Purpose : Builds demo/data.json, the single data file read by the web demo.
                   The demo site (HTML/JavaScript) cannot run Python, so the needed tours
                   and results are precomputed and exported as one JSON file.
Author  : Chaewon Jeong (PM)
Usage   : 1) The final experiment CSVs must be in results/
            (exp1_exact.csv, exp2_summary.csv, exp2_raw.csv, exp3_cooling.csv)
                   2) python export_demo.py            # about 2 minutes
                   3) The demo site then only needs to load demo/data.json
================================================================

[Contents of data.json]
    instances : coordinates (for drawing), official optimum, example tours and lengths of 6 algorithms per instance
    stats     : official experiment numbers (copied from the results/ CSVs) -> always display these
    sa_replay : SA replay frames (kroA100, ~150 frames)
    twoopt_replay : 2-opt untangling crossings one by one (kroA100, ~100 frames)
    race      : best-so-far of SA, Tabu, GA, ACO from the same NN start (kroA100, seed 0)
    (The multi-truck plans are not in the main demo; vrp_split.py writes them separately.)

[Notes]
    - Example tours are recomputed when this script runs, so they can differ slightly from the official means.
        Show "example tour length" and "official mean (10 runs)" separately.
    - Coordinates are for drawing (x, y). burma14 is lat/lon, so it is stored as (lon, lat).
        Screen y grows downward (SVG/canvas), so flip y when drawing.
"""
import csv
import json
import os

from common import OPTIMA, load_instance, tour_length
from algorithms.heuristics import nearest_neighbor, two_opt, two_opt_delta, apply_two_opt, valid_move
from algorithms.sa import simulated_annealing
from algorithms.metaheuristics import tabu_search, genetic_algorithm
from algorithms.aco import ant_colony

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")
OUT_DIR = os.path.join(ROOT, "demo")

INSTANCES = ["burma14", "berlin52", "kroA100", "ch150", "a280"]
TIME_BUDGET = {"burma14": 1, "berlin52": 3, "kroA100": 5, "ch150": 7, "a280": 10}
META = {"SA": simulated_annealing, "Tabu": tabu_search, "GA": genetic_algorithm, "ACO": ant_colony}
REPLAY_INSTANCE, REPLAY_FRAMES = "kroA100", 150


def read_csv(name):
    path = os.path.join(RESULTS, name)
    if not os.path.exists(path):
        raise SystemExit(f"{path}  is missing. Put the final experiment CSVs in results/.")
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:                      # parse numbers as numbers
        for k, v in r.items():
            try:
                r[k] = int(v)
            except ValueError:
                try:
                    r[k] = float(v)
                except ValueError:
                    pass
    return rows


def display_xy(name, coords):
    if name == "burma14":               # GEO: (lat, lon) -> drawing order (lon, lat)
        return [[round(y, 4), round(x, 4)] for x, y in coords]
    return [[round(x, 2), round(y, 2)] for x, y in coords]


def main():
    data = {"instances": {}, "stats": {}, "sa_replay": {}, "twoopt_replay": {}, "race": {}}

    # 1) Official numbers (copied from the final CSVs)
    for key, name in [("exp1", "exp1_exact.csv"), ("exp2_summary", "exp2_summary.csv"),
                      ("exp2_raw", "exp2_raw.csv"), ("exp3_cooling", "exp3_cooling.csv")]:
        data["stats"][key] = read_csv(name)
    print("Loaded the 4 official result CSVs.")

    # 2) Example tours per instance
    for name in INSTANCES:
        coords, dist = load_instance(name)
        nn_tour, nn_len = nearest_neighbor(dist)
        to_tour, to_len = two_opt(dist, nn_tour)
        tours = {"NN": (nn_tour, nn_len), "2-opt": (to_tour, to_len)}
        histories = {}
        for algo, fn in META.items():
            t, length, hist = fn(dist, nn_tour, TIME_BUDGET[name], 0)
            tours[algo] = (t, length)
            histories[algo] = [[round(h[0], 3), h[1]] for h in hist]
        if name == REPLAY_INSTANCE:
            data["race"] = {"instance": name, "optimum": OPTIMA[name], "time_budget_sec": TIME_BUDGET[name],
                            "start_length": nn_len, "histories": histories}
        data["instances"][name] = {
            "n": len(dist),
            "optimum": OPTIMA[name],
            "time_budget_sec": TIME_BUDGET[name],
            "xy": display_xy(name, coords),
            "tours": {a: t for a, (t, _) in tours.items()},
            "example_lengths": {a: l for a, (_, l) in tours.items()},
        }
        print(f"  {name:9s} example tours done  " +
              "  ".join(f"{a} {l}" for a, (_, l) in tours.items()))

    # 3) SA replay frames
    coords, dist = load_instance(REPLAY_INSTANCE)
    nn_tour, _ = nearest_neighbor(dist)
    snaps = []
    simulated_annealing(dist, nn_tour, TIME_BUDGET[REPLAY_INSTANCE], 0, snapshots=snaps)
    N, F = len(snaps), REPLAY_FRAMES
    idx = sorted({min(N - 1, int((i / F) ** 2 * (N - 1))) for i in range(F + 1)})  # denser frames early, where most change happens
    data["sa_replay"] = {
        "instance": REPLAY_INSTANCE,
        "optimum": OPTIMA[REPLAY_INSTANCE],
        "nn_length": tour_length(nn_tour, dist),
        "frames": [{"t": round(snaps[i][0], 3), "tour": snaps[i][1], "current": snaps[i][2],
                    "best": snaps[i][3], "T": round(snaps[i][4], 4)} for i in idx],
        "curve": [{"t": round(s[0], 3), "current": s[2], "best": s[3], "T": round(s[4], 4)}
                  for s in snaps[::max(1, N // 600)]],
    }
    print(f"SA replay frames:  {len(idx)}")

    # 4) 2-opt replay frames: same loop order as heuristics.two_opt, recording the tour after each improvement
    coords, dist = load_instance(REPLAY_INSTANCE)
    tour, _ = nearest_neighbor(dist)
    n = len(tour)
    steps = [list(tour)]
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if valid_move(n, i, j) and two_opt_delta(tour, dist, i, j) < 0:
                    apply_two_opt(tour, i, j)
                    steps.append(list(tour))
                    improved = True
    k = max(1, len(steps) // 100)
    picked = steps[::k] + ([steps[-1]] if (len(steps) - 1) % k else [])
    data["twoopt_replay"] = {"instance": REPLAY_INSTANCE, "optimum": OPTIMA[REPLAY_INSTANCE],
                             "total_moves": len(steps) - 1,
                             "frames": [{"tour": t, "length": tour_length(t, dist)} for t in picked]}
    print(f"2-opt replay frames:  {len(picked)} (improving moves: {len(steps) - 1})")

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, "data.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"\nSaved: demo/data.json ({os.path.getsize(path) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()

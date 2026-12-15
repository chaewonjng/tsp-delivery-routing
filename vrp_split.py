"""
================================================================
File    : vrp_split.py
Purpose : Experiment 4. Turns a TSP tour into a multi-truck delivery plan,
                   using the "route-first, cluster-second" approach from logistics.
                       1) Route first   : build one giant tour over all stops (NN / 2-opt / SA).
                       2) Cluster second: leave the depot and deliver in tour order; when a truck is full
                                                             (Q stops), it returns to the depot and the next truck continues.
                   The split is identical for all algorithms, so differences come only from tour quality.
Author  : Chaewon Jeong
Usage   : python vrp_split.py            # ~1-2 min; writes CSV, figures and demo JSON to results/
                   python vrp_split.py --quick    # smoke test (a few seconds)
                   python vrp_split.py --figures-only   # redraw the maps without re-running the experiment
Outputs : results/vrp_split.csv      trucks, total distance and saving vs NN per capacity (official Exp 4 numbers)
                   results/vrp_distance.png   bar chart of total distance per capacity
                   results/vrp_routes.png     map of NN-based vs SA-based truck routes
                   results/vrp_demo.json      data for the truck demo (coordinates, depot, truck routes per capacity)
================================================================

[Assumptions]
    - Depot: the stop closest to the centroid of all stops
    - Demand: one unit per stop (all parcels the same size)
                    -> truck capacity Q = maximum number of stops per truck
    - Trucks: ceil(customers / Q), identical for every tour -> the comparison is total distance for the same fleet
    - Direction: the giant tour is split both forwards and backwards and the shorter plan is used (same for all algorithms)
"""
import argparse
import csv
import json
import math
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from common import load_instance  # noqa: E402
from algorithms.heuristics import nearest_neighbor, two_opt  # noqa: E402
from algorithms.sa import simulated_annealing  # noqa: E402

# ----------------------------------------------------------------------
# Experiment settings
# ----------------------------------------------------------------------
INSTANCES = ["kroA100", "a280"]
TIME_BUDGET = {"kroA100": 5, "a280": 10}      # same budget as Experiment 2 in run_all.py
CAPACITIES = [10, 20, 40]                      # max stops per truck
N_SEEDS = 5                                    # number of SA runs
MAP_INSTANCE, MAP_Q = "kroA100", 20            # instance and capacity used for the map figure

ALGOS = ["NN", "2-opt", "SA"]
COLOR = {"NN": "#e87ba4", "2-opt": "#008300", "SA": "#2a78d6"}
TRUCK_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6", "#e34948"]
INK, INK2, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#fcfcfb"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


# ----------------------------------------------------------------------
# Route-first, Cluster-second
# ----------------------------------------------------------------------
def pick_depot(coords):
    """Choose the stop closest to the centroid of all stops as the depot"""
    cx = sum(x for x, _ in coords) / len(coords)
    cy = sum(y for _, y in coords) / len(coords)
    return min(range(len(coords)), key=lambda i: (coords[i][0] - cx) ** 2 + (coords[i][1] - cy) ** 2)


def split_tour(tour, depot, Q, dist):
    """
    Rotate the giant tour to start at the depot, then cut it into consecutive chunks of Q stops.
    Both directions are tried and the plan with the shorter total distance is returned.
    Returns: (list of truck routes, total distance)   truck route = [depot, c1, c2, ..., depot]
    """
    k = tour.index(depot)
    customers = tour[k + 1:] + tour[:k]          # stops in tour order, starting after the depot
    best = None
    for order in (customers, customers[::-1]):
        routes = [[depot] + order[i:i + Q] + [depot] for i in range(0, len(order), Q)]
        total = sum(dist[r[j]][r[j + 1]] for r in routes for j in range(len(r) - 1))
        if best is None or total < best[1]:
            best = (routes, total)
    return best


def check_split(routes, depot, n, Q):
    """Checks every stop is visited exactly once and no truck exceeds Q stops"""
    visited = [c for r in routes for c in r[1:-1]]
    assert sorted(visited) == sorted(set(range(n)) - {depot}), "missing or duplicated stop"
    assert all(len(r) - 2 <= Q for r in routes), "capacity exceeded"
    assert all(r[0] == depot and r[-1] == depot for r in routes), "route does not start/end at the depot"


# ----------------------------------------------------------------------
# Experiment
# ----------------------------------------------------------------------
def style_axes(ax):
    ax.set_facecolor(SURFACE)
    ax.grid(True, axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK2)
    ax.xaxis.label.set_color(INK2)
    ax.yaxis.label.set_color(INK2)
    ax.title.set_color(INK)


def save_fig(fig, name):
    fig.patch.set_facecolor(SURFACE)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), dpi=160)
    plt.close(fig)
    print(f"  saved: results/{name}")


def _hull(points):
    """Convex hull (used to shade the area served by each truck)"""
    pts = sorted(set(map(tuple, points)))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def draw_route_maps(demo):
    """Truck route maps: NN / 2-opt / SA-based plans side by side (seed-0 routes from results/vrp_demo.json)"""
    inst = demo["instances"][MAP_INSTANCE]
    xy, depot = inst["xy"], inst["depot"]
    plans = inst["plans"][str(MAP_Q)]
    nn_total = plans["NN"]["total_distance"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.3))
    for ax, algo in zip(axes, ["NN", "2-opt", "SA"]):
        routes, total = plans[algo]["routes"], plans[algo]["total_distance"]
        for t, r in enumerate(routes):
            color = TRUCK_COLORS[t % len(TRUCK_COLORS)]
            stops = r[1:-1]
            hull = _hull([xy[c] for c in stops])
            if len(hull) >= 3:   # area served by this truck
                ax.fill([p[0] for p in hull], [p[1] for p in hull], color=color, alpha=0.13, linewidth=0)
            ax.plot([xy[c][0] for c in stops], [xy[c][1] for c in stops], color=color, linewidth=2.2,
                    label=f"truck {t + 1}")
            for a, b in ((r[0], r[1]), (r[-2], r[-1])):   # depot legs drawn as grey dashed lines
                ax.plot([xy[a][0], xy[b][0]], [xy[a][1], xy[b][1]], color=AXIS, linewidth=1, linestyle="--")
        ax.scatter([p[0] for i, p in enumerate(xy) if i != depot], [p[1] for i, p in enumerate(xy) if i != depot],
                   s=9, color=INK, zorder=3)
        ax.scatter([xy[depot][0]], [xy[depot][1]], s=240, marker="*", color=INK, edgecolor=SURFACE,
                   linewidth=1.5, zorder=4, label="depot")
        saving = "" if algo == "NN" else f"  (−{100 * (nn_total - total) / nn_total:.0f}% vs NN)"
        ax.set_title(f"{algo}-based plan\ntotal distance {total}{saving}", color=INK, fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_aspect("equal")
        ax.set_facecolor(SURFACE)
        for sp in ax.spines.values():
            sp.set_color(AXIS)
    axes[2].legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
    fig.suptitle(f"{MAP_INSTANCE}: {len(xy) - 1} stops, {len(plans['NN']['routes'])} trucks of {MAP_Q} stops each. "
                 "Shaded area = each truck's territory, dashed = trips to/from the depot",
                 color=INK2, fontsize=10)
    save_fig(fig, "vrp_routes.png")


def main(quick):
    os.makedirs(OUT, exist_ok=True)
    n_seeds = 2 if quick else N_SEEDS
    scale = 0.2 if quick else 1.0
    rows, map_data = [], {}
    demo = {"instances": {}}

    for inst in INSTANCES:
        coords, dist = load_instance(inst)
        n = len(dist)
        depot = pick_depot(coords)
        budget = TIME_BUDGET[inst] * scale
        print(f"\n[{inst}] {n - 1} stops + 1 depot (depot = city {depot}), SA {budget:g} s x {n_seeds} runs")

        nn_tour, _ = nearest_neighbor(dist)
        to_tour, _ = two_opt(dist, nn_tour)
        tours = {"NN": [nn_tour], "2-opt": [to_tour]}
        tours["SA"] = [simulated_annealing(dist, nn_tour, budget, seed)[0] for seed in range(n_seeds)]
        demo["instances"][inst] = {"xy": [[round(x, 2), round(y, 2)] for x, y in coords],
                                   "depot": depot, "plans": {}}

        for Q in CAPACITIES:
            for algo in ALGOS:
                totals = []
                for seed, tour in enumerate(tours[algo]):
                    routes, total = split_tour(tour, depot, Q, dist)
                    check_split(routes, depot, n, Q)
                    totals.append(total)
                    if inst == MAP_INSTANCE and Q == MAP_Q and seed == 0:
                        map_data[algo] = (routes, total)
                    if seed == 0:
                        demo["instances"][inst]["plans"].setdefault(str(Q), {})[algo] = {
                            "routes": routes, "total_distance": total}
                rows.append({
                    "instance": inst, "customers": n - 1, "capacity_Q": Q,
                    "trucks": math.ceil((n - 1) / Q), "algo": algo, "runs": len(totals),
                    "mean_total_distance": round(statistics.mean(totals), 1),
                    "best_total_distance": min(totals),
                })
            nn_d = next(r["mean_total_distance"] for r in rows
                        if r["instance"] == inst and r["capacity_Q"] == Q and r["algo"] == "NN")
            line = "  ".join(
                f"{r['algo']} {r['mean_total_distance']:.0f}"
                + ("" if r["algo"] == "NN" else f" ({100 * (nn_d - r['mean_total_distance']) / nn_d:.1f}% shorter)")
                for r in rows if r["instance"] == inst and r["capacity_Q"] == Q)
            print(f"  Q={Q:2d} ({math.ceil((n - 1) / Q)} trucks)  {line}")

    # Add the saving-vs-NN column
    for r in rows:
        nn_d = next(x["mean_total_distance"] for x in rows if x["instance"] == r["instance"]
                    and x["capacity_Q"] == r["capacity_Q"] and x["algo"] == "NN")
        r["saving_vs_nn_pct"] = round(100 * (nn_d - r["mean_total_distance"]) / nn_d, 2)

    path = os.path.join(OUT, "vrp_split.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("  saved: results/vrp_split.csv")

    demo["summary"] = rows
    with open(os.path.join(OUT, "vrp_demo.json"), "w", encoding="utf-8") as f:
        json.dump(demo, f, ensure_ascii=False, separators=(",", ":"))
    print("  saved: results/vrp_demo.json")

    # ---- Figure 1: total distance per capacity (one panel per instance) ----
    fig, axes = plt.subplots(1, len(INSTANCES), figsize=(6 * len(INSTANCES), 4.5))
    width = 0.26
    for ax, inst in zip(axes, INSTANCES):
        for k, algo in enumerate(ALGOS):
            vals = [next(r["mean_total_distance"] for r in rows if r["instance"] == inst
                         and r["capacity_Q"] == Q and r["algo"] == algo) for Q in CAPACITIES]
            xs = [i + (k - 1) * width for i in range(len(CAPACITIES))]
            ax.bar(xs, vals, width=width, color=COLOR[algo], edgecolor=SURFACE, linewidth=2, label=algo)
            if algo == "SA":
                for x, v, Q in zip(xs, vals, CAPACITIES):
                    s = next(r["saving_vs_nn_pct"] for r in rows if r["instance"] == inst
                             and r["capacity_Q"] == Q and r["algo"] == "SA")
                    ax.text(x, v, f"-{s:.0f}%", ha="center", va="bottom", fontsize=8, color=INK)
        n_c = next(r["customers"] for r in rows if r["instance"] == inst)
        ax.set_xticks(range(len(CAPACITIES)))
        ax.set_xticklabels([f"Q={Q}\n({math.ceil(n_c / Q)} trucks)" for Q in CAPACITIES], fontsize=9)
        ax.set_ylabel("total driving distance (all trucks)")
        ax.set_title(f"{inst}: {n_c} stops from one depot")
        style_axes(ax)
    axes[0].legend(frameon=False)
    fig.suptitle("Same trucks, shorter driving: splitting a better TSP route (labels: SA vs NN)",
                 color=INK, fontsize=11)
    save_fig(fig, "vrp_distance.png")

    draw_route_maps(demo)
    print("\nDone. See the results/ folder.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true", help="short smoke-test run")
    p.add_argument("--figures-only", action="store_true",
                   help="redraw the maps from results/vrp_demo.json without re-running")
    args = p.parse_args()
    if args.figures_only:
        with open(os.path.join(OUT, "vrp_demo.json"), encoding="utf-8") as f:
            draw_route_maps(json.load(f))
    else:
        main(args.quick)

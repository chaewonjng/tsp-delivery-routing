"""
================================================================
파일   : vrp_split.py
목적   : TSP 경로를 실제 배송 계획(트럭 여러 대)으로 바꿔 보는 추가 실험입니다.
         물류에서 쓰는 "Route-first, Cluster-second" 방식입니다.
           1) Route first   : 모든 배송지를 도는 큰 경로 하나를 구합니다 (NN / 2-opt / SA).
           2) Cluster second: 창고에서 출발해 그 경로 순서대로 배송하다가,
                              트럭이 꽉 차면(Q곳) 창고로 돌아가고 다음 트럭이 이어서 출발합니다.
         같은 방식으로 나누므로, 결과 차이는 순수하게 "처음 경로의 품질" 차이입니다.
담당   : 정채원
사용법 : python vrp_split.py            # 약 1~2분, results/ 에 CSV, 그래프, 데모용 JSON 저장
         python vrp_split.py --quick    # 동작 확인용 (몇 초)
         python vrp_split.py --figures-only   # 실험은 다시 돌리지 않고 지도 그림만 다시 그림
결과   : results/vrp_split.csv      적재량별 트럭 수, 총 주행 거리, NN 대비 단축률 (실험 4 공식 수치)
         results/vrp_distance.png   적재량별 총 주행 거리 막대그래프
         results/vrp_routes.png     NN 기반 vs SA 기반 트럭 경로 지도
         results/vrp_demo.json      트럭 배송 데모용 데이터 (좌표, 창고, 적재량별 트럭 경로)
================================================================

[가정] (보고서에 그대로 적어 주세요)
  - 창고: 모든 배송지 좌표의 중심에 가장 가까운 지점 1곳
  - 물량: 배송지 1곳 = 짐 1개 (모두 같은 크기)
          -> 트럭 적재량 Q = 트럭 1대가 들르는 최대 배송지 수
  - 트럭 대수: 배송지 수 / Q 를 올림 (어느 경로든 같음) -> 비교 핵심은 "같은 대수로 총 몇 km 달리나"
  - 경로 방향: 큰 경로를 정방향/역방향 두 가지로 나눠 보고 더 짧은 쪽을 씀 (모든 알고리즘에 동일하게 적용)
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
# 실험 설정
# ----------------------------------------------------------------------
INSTANCES = ["kroA100", "a280"]
TIME_BUDGET = {"kroA100": 5, "a280": 10}      # run_all.py 실험 2와 같은 시간
CAPACITIES = [10, 20, 40]                      # 트럭 1대가 들르는 최대 배송지 수
N_SEEDS = 5                                    # SA 반복 횟수
MAP_INSTANCE, MAP_Q = "kroA100", 20            # 지도 그림에 쓸 데이터와 적재량

ALGOS = ["NN", "2-opt", "SA"]
COLOR = {"NN": "#e87ba4", "2-opt": "#008300", "SA": "#2a78d6"}
TRUCK_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#6250d6", "#e34948"]
INK, INK2, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#fcfcfb"

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


# ----------------------------------------------------------------------
# Route-first, Cluster-second
# ----------------------------------------------------------------------
def pick_depot(coords):
    """모든 배송지 좌표의 중심에 가장 가까운 지점을 창고로 정합니다"""
    cx = sum(x for x, _ in coords) / len(coords)
    cy = sum(y for _, y in coords) / len(coords)
    return min(range(len(coords)), key=lambda i: (coords[i][0] - cx) ** 2 + (coords[i][1] - cy) ** 2)


def split_tour(tour, depot, Q, dist):
    """
    큰 경로(tour)를 창고에서 시작하도록 돌린 뒤, 순서대로 Q곳씩 끊어 트럭 경로로 나눕니다.
    정방향/역방향 중 총 거리가 짧은 쪽을 돌려줍니다.
    반환: (트럭 경로 목록, 총 주행 거리)   트럭 경로 = [depot, c1, c2, ..., depot]
    """
    k = tour.index(depot)
    customers = tour[k + 1:] + tour[:k]          # 창고 다음부터 한 바퀴 순서
    best = None
    for order in (customers, customers[::-1]):
        routes = [[depot] + order[i:i + Q] + [depot] for i in range(0, len(order), Q)]
        total = sum(dist[r[j]][r[j + 1]] for r in routes for j in range(len(r) - 1))
        if best is None or total < best[1]:
            best = (routes, total)
    return best


def check_split(routes, depot, n, Q):
    """모든 배송지를 정확히 한 번씩 방문하고, 트럭마다 Q곳 이하인지 확인합니다"""
    visited = [c for r in routes for c in r[1:-1]]
    assert sorted(visited) == sorted(set(range(n)) - {depot}), "배송지 누락 또는 중복"
    assert all(len(r) - 2 <= Q for r in routes), "적재량 초과"
    assert all(r[0] == depot and r[-1] == depot for r in routes), "창고에서 출발/도착하지 않음"


# ----------------------------------------------------------------------
# 실험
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
    print(f"  저장: results/{name}")


def _hull(points):
    """볼록 껍질 (트럭이 맡은 구역을 칠할 때 사용)"""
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
    """트럭 경로 지도: NN / 2-opt / SA 기반 계획을 나란히 (results/vrp_demo.json 의 seed 0 경로 사용)"""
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
            if len(hull) >= 3:   # 이 트럭이 맡은 구역
                ax.fill([p[0] for p in hull], [p[1] for p in hull], color=color, alpha=0.13, linewidth=0)
            ax.plot([xy[c][0] for c in stops], [xy[c][1] for c in stops], color=color, linewidth=2.2,
                    label=f"truck {t + 1}")
            for a, b in ((r[0], r[1]), (r[-2], r[-1])):   # 창고 왕복은 회색 점선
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
        print(f"\n[{inst}] 배송지 {n - 1}곳 + 창고 1곳 (창고 = {depot}번 지점), SA {budget:g}초 x {n_seeds}회")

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
                + ("" if r["algo"] == "NN" else f" ({100 * (nn_d - r['mean_total_distance']) / nn_d:.1f}% 단축)")
                for r in rows if r["instance"] == inst and r["capacity_Q"] == Q)
            print(f"  Q={Q:2d} (트럭 {math.ceil((n - 1) / Q)}대)  {line}")

    # NN 대비 단축률 열 추가
    for r in rows:
        nn_d = next(x["mean_total_distance"] for x in rows if x["instance"] == r["instance"]
                    and x["capacity_Q"] == r["capacity_Q"] and x["algo"] == "NN")
        r["saving_vs_nn_pct"] = round(100 * (nn_d - r["mean_total_distance"]) / nn_d, 2)

    path = os.path.join(OUT, "vrp_split.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("  저장: results/vrp_split.csv")

    demo["summary"] = rows
    with open(os.path.join(OUT, "vrp_demo.json"), "w", encoding="utf-8") as f:
        json.dump(demo, f, ensure_ascii=False, separators=(",", ":"))
    print("  저장: results/vrp_demo.json")

    # ---- 그래프 1: 적재량별 총 주행 거리 (데이터별 패널) ----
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
    print("\n완료되었습니다. results/ 폴더를 확인해 주세요.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--quick", action="store_true", help="동작 확인용 짧은 실행")
    p.add_argument("--figures-only", action="store_true",
                   help="실험은 다시 돌리지 않고 results/vrp_demo.json 으로 지도만 다시 그림")
    args = p.parse_args()
    if args.figures_only:
        with open(os.path.join(OUT, "vrp_demo.json"), encoding="utf-8") as f:
            draw_route_maps(json.load(f))
    else:
        main(args.quick)

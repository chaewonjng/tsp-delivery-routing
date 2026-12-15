"""
================================================================
File    : animate_sa.py
Purpose : SA mini-simulation for the presentation.
                   While hot, the tour deliberately gets worse at times; as it cools, crossings
                   untangle and the tour settles. This script animates that process.
                       left : the tour SA is currently holding (current, not best)
                       right: gap to optimum of the current / best tour over time
Author  : Chaewon Jeong (PM)
Usage   : run from the repository root:
           python animate_sa.py                          # kroA100 -> results/sa_animation.gif (for slides, ~30 s)
           python animate_sa.py --show                   # play in a window instead of saving a GIF (live demo)
           python animate_sa.py --instance berlin52 --time 3
                  Not part of the reported results, so any machine can run it.
================================================================
"""
import argparse
import os

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

from common import OPTIMA, load_instance, gap_percent
from algorithms.heuristics import nearest_neighbor
from algorithms.sa import simulated_annealing

SA_BLUE = "#2a78d6"
SA_LIGHT = "#9fc3ee"
INK, INK2, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#fcfcfb"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--instance", default="kroA100")
    p.add_argument("--time", type=float, default=5.0, help="SA run time (seconds)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--frames", type=int, default=120, help="number of animation frames")
    p.add_argument("--fps", type=int, default=15)
    p.add_argument("--show", action="store_true", help="play in a window instead of saving a GIF")
    args = p.parse_args()
    if not args.show:
        matplotlib.use("Agg")

    coords, dist = load_instance(args.instance)
    opt = OPTIMA[args.instance]
    nn_tour, _ = nearest_neighbor(dist)

    # 1) Run SA once, saving the tour at every epoch
    snaps = []
    print(f"Running SA... ({args.instance}, {args.time}s)")
    simulated_annealing(dist, nn_tour, args.time, args.seed, snapshots=snaps)

    # 2) Pick `frames` snapshots. Most change happens early (hot phase), so frames are denser there:
    #    (i/F)^2 spacing puts half of the frames in the first 25% of the time; first/last frames are held longer
    N, F = len(snaps), args.frames
    idx = sorted({min(N - 1, int((i / F) ** 2 * (N - 1))) for i in range(F + 1)})
    picked = [snaps[i] for i in idx]
    hold = args.fps  # hold 1 s on the first and last frame
    frames = [picked[0]] * hold + picked + [picked[-1]] * (hold * 2)

    ts = [s[0] for s in snaps]
    cur_gaps = [gap_percent(s[2], opt) for s in snaps]
    best_gaps = [gap_percent(s[3], opt) for s in snaps]

    # 3) Set up the figure
    fig, (ax_r, ax_g) = plt.subplots(1, 2, figsize=(12, 5.2),
                                     gridspec_kw={"width_ratios": [1.1, 1]})
    fig.patch.set_facecolor(SURFACE)
    xs_all = [c[0] for c in coords]
    ys_all = [c[1] for c in coords]

    ax_r.set_facecolor(SURFACE)
    ax_r.set_aspect("equal")
    ax_r.set_xticks([])
    ax_r.set_yticks([])
    for s in ax_r.spines.values():
        s.set_color(AXIS)
    route_line, = ax_r.plot([], [], color=SA_BLUE, linewidth=1.6)
    ax_r.scatter(xs_all, ys_all, s=12, color=INK, zorder=3)
    title = ax_r.set_title("", color=INK, fontsize=11)

    ax_g.set_facecolor(SURFACE)
    ax_g.set_xlim(0, args.time)
    ax_g.set_ylim(0, max(cur_gaps) * 1.05)
    ax_g.grid(True, color=GRID, linewidth=0.8)
    ax_g.set_axisbelow(True)
    for side in ("top", "right"):
        ax_g.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax_g.spines[side].set_color(AXIS)
    ax_g.tick_params(colors=INK2)
    ax_g.set_xlabel("time (s)", color=INK2)
    ax_g.set_ylabel("gap from optimum (%)", color=INK2)
    ax_g.set_title("Hot: accepts worse routes  →  Cold: only improvements", color=INK, fontsize=11)
    cur_curve, = ax_g.plot([], [], color=SA_LIGHT, linewidth=1.2, label="current route")
    best_curve, = ax_g.plot([], [], color=SA_BLUE, linewidth=2, label="best so far")
    ax_g.legend(frameon=False, loc="upper right")
    status = ax_g.text(0.98, 0.70, "", transform=ax_g.transAxes, ha="right",
                       color=INK2, fontsize=10)
    fig.tight_layout()

    # 4) Update the figure for each frame
    def update(frame):
        t, tour, cur_len, best_len, T = frame
        route_x = [coords[c][0] for c in tour] + [coords[tour[0]][0]]
        route_y = [coords[c][1] for c in tour] + [coords[tour[0]][1]]
        route_line.set_data(route_x, route_y)
        title.set_text(f"SA on {args.instance}   t = {t:4.2f}s   current length {cur_len}"
                       f"  (gap {gap_percent(cur_len, opt):.1f}%)")
        upto = sum(1 for x in ts if x <= t)
        cur_curve.set_data(ts[:upto], cur_gaps[:upto])
        best_curve.set_data(ts[:upto], best_gaps[:upto])
        status.set_text(f"temperature T = {T:,.1f}\nbest gap = {gap_percent(best_len, opt):.2f}%")
        return route_line, title, cur_curve, best_curve, status

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / args.fps, blit=False)

    if args.show:
        plt.show()
    else:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "sa_animation.gif")
        print(f"Writing GIF... ({len(frames)} frames)")
        anim.save(out, writer=PillowWriter(fps=args.fps), dpi=90)
        print("Saved: results/sa_animation.gif")


if __name__ == "__main__":
    main()

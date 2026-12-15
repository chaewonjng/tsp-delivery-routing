# Planning Delivery Routes with TSP Algorithms

### Choosing between exact, greedy and metaheuristic route planners: how much route quality you get for each second of computation

> **Course:** Algorithms (DCCS309) · **Team A2:** Chaewon Jeong (PM), Hyojin Lim, Hyeonbin Kim
> **This repository:** Chaewon Jeong's individual submission. It contains the full team codebase plus my own write-up, the Experiment 4 (multi-truck) code and results, and an extra GA + local search experiment.

| | |
|---|---|
| 🎬 **Presentation video** | **https://www.youtube.com/watch?v=gxYwUeb-q8w** |
| 🖥️ **Interactive demo** | https://tsp-route-lab.netlify.app/ |
| 📂 **Team repository** | `chaewonjng/algorithm-a2-project-tsp` (private, course team repo) |

[![Presentation video](https://img.youtube.com/vi/gxYwUeb-q8w/hqdefault.jpg)](https://www.youtube.com/watch?v=gxYwUeb-q8w)

---

## TL;DR

- **Exact algorithms reach their limit at about 20 stops.** Held-Karp needed 7.0 s for 20 cities and grows about 2.2× per extra city. Brute Force needed 2.5 s for only 11 cities.
- **Greedy Nearest Neighbor (NN) is instant, but its routes are 19–31% longer than optimal.**
- **Simulated Annealing (SA) solves 280 stops in 10 s with a mean gap of 3.6%.** It gets around both problems: exact methods are too slow and greedy routes are too long.
- **The gain does not come from SA alone.** Tabu Search and ACO (with 2-opt) perform at a similar level. Only the GA, which has no local search, falls behind. The deciding factor is **a way to escape local optima combined with local search.**
- **Better tours also save distance in multi-truck delivery plans.** Using a route-first, cluster-second split with the same number of trucks, SA-based plans drive **7.7–18.6% less** than NN-based plans.

---

## Table of contents

1. [Why route order matters in logistics](#1-why-route-order-matters-in-logistics)
2. [Problem definition](#2-problem-definition)
3. [The algorithms](#3-the-algorithms)
4. [Experimental design: a fair comparison](#4-experimental-design-a-fair-comparison)
5. [Experiment 1: where exact algorithms hit the wall](#5-experiment-1-where-exact-algorithms-hit-the-wall)
6. [Experiment 2: quality under a fixed time budget](#6-experiment-2-quality-under-a-fixed-time-budget)
7. [Experiment 3: how SA escapes local optima](#7-experiment-3-how-sa-escapes-local-optima)
8. [Experiment 4: from one tour to a fleet of trucks](#8-experiment-4-from-one-tour-to-a-fleet-of-trucks)
9. [Extra experiment: does local search rescue the GA?](#9-extra-experiment-does-local-search-rescue-the-ga)
10. [Trade-offs: which algorithm to choose](#10-trade-offs-which-algorithm-to-choose)
11. [Hypotheses vs. results](#11-hypotheses-vs-results)
12. [Limitations and future work](#12-limitations-and-future-work)
13. [Reproducing the results](#13-reproducing-the-results)
14. [Repository structure](#14-repository-structure)
15. [References](#15-references)

---

## 1. Why route order matters in logistics

The last leg of a parcel's trip, from a local depot to the customer's door, is the most expensive part of shipping. Industry estimates put last-mile delivery at about **53% of total shipping cost in 2023, up from 41% in 2018** [1]. On that leg, a driver with a fixed set of stops faces one main decision: **in what order to visit them.**

Small improvements add up at fleet scale. UPS's ORION route-optimization system was expected to cut **about 100 million miles and 10 million gallons of fuel per year**, saving $300–400 million annually in the U.S. [2, 3]. UPS has also said that removing **one mile per driver per day is worth about $50 million a year** [3].

So the real question for a planner is not "A to B" but *"given these stops, which visiting order is shortest, and how long can I afford to compute it?"* That question is the Traveling Salesman Problem.

## 2. Problem definition

Given *n* stops and the distance between every pair, find the **shortest closed tour** that visits every stop exactly once and returns to the start.

- **Search space:** a symmetric instance has (n−1)!/2 distinct tours. With 20 stops that is already about 6 × 10¹⁶ tours.
- **Hardness:** TSP is NP-hard [4]. No known algorithm solves every instance in polynomial time, so exact methods must grow exponentially.
- **Quality metric:** we use benchmark instances with **known optimal tour lengths** and report the
  **gap = (tour length − optimal length) / optimal length × 100%**. A gap of 0% means optimal; lower is better.

This gives us **two axes** for every algorithm: **route quality** (gap) and **planning time** (seconds). Logistics needs both, because routes are re-planned every day, and again whenever orders or traffic change.

## 3. The algorithms

We arranged the methods on a 2×2 framing (naive vs. sophisticated, exact vs. heuristic) and added four comparison methods to test whether SA's advantage is specific to SA.

| | Naive | Sophisticated |
|---|---|---|
| **Exact** (always optimal, slow) | Brute Force | Held-Karp dynamic programming |
| **Heuristic** (fast, approximate) | Nearest Neighbor | **Simulated Annealing** (main method) |
| *Comparison methods* | 2-opt local search | Tabu Search, Genetic Algorithm, Ant Colony Optimization |

| Algorithm | Idea | Time per run | Implementation notes (this repo) |
|---|---|---|---|
| **Brute Force** | Try every permutation | O(n!) | Fixes city 0 and enumerates the rest |
| **Held-Karp** [5] | DP over (visited set, last city), so no subproblem is solved twice | O(n²·2ⁿ) time, O(n·2ⁿ) memory | Bitmask DP with flat arrays (~12 B/state) |
| **Nearest Neighbor** | Always go to the closest unvisited stop | O(n²) | Starts from city 0; deterministic |
| **2-opt** [6] | Remove two edges, reconnect by reversing a segment; repeat while it shortens the tour | O(n²) per pass | First-improvement; each move is evaluated in **O(1)** from the 4 changed edges |
| **Simulated Annealing** [7] | 2-opt moves, but a *worse* move is accepted with probability e^(−Δ/T); T cools over time | time budget | Geometric, **time-based** cooling T = T₀·0.001^(t / t_cool). T₀ = mean edge length of the start tour, so a one-edge-longer move starts at ~37% acceptance. Keeps the best tour seen |
| **Tabu Search** [8] | Pick the best of 10n candidate 2-opt moves each step, even if worse; forbid recently removed edges | time budget | Tenure max(10, n/10); aspiration if a move beats the best |
| **Genetic Algorithm** [9] | Evolve a population of tours by crossover and mutation | time budget | Pop 50, Order Crossover (OX), inversion mutation 0.2, tournament k = 3, elitism 2. **No local search** (deliberate) |
| **Ant Colony (ACO)** [10, 11] | Ants build tours guided by pheromone (τ^α) and closeness (η^β); good edges get reinforced | time budget | 20 ants, α = 1, β = 3, evaporation ρ = 0.2, τ₀ from the NN tour, elite reinforcement, **2-opt on each iteration's best tour** |

> **Why ACO + 2-opt?** In early tests, plain ACO could not even improve on the NN tour for a280 (about 22% gap, zero improvements) because it completed too few iterations within the time budget. Combining ACO with local search is standard practice [10], so the final version applies 2-opt to each iteration's best tour.

## 4. Experimental design: a fair comparison

Comparing metaheuristics is only meaningful if they get equal resources. Every metaheuristic run therefore used:

| Rule | Setting |
|---|---|
| Same data | 5 TSPLIB instances [12] with proven optima: **burma14** (real cities in Myanmar), **berlin52** (locations in Berlin), **kroA100**, **ch150**, **a280** (drill holes on a circuit board) |
| Same start | All metaheuristics start from the **same NN tour** |
| Same time budget | Wall-clock limit grows with size: 1 s / 3 s / 5 s / 7 s / 10 s |
| Repetitions | **10 seeds (0–9)** per algorithm per instance; mean, std, best and worst reported |
| Same machine | The final runs were executed in one session on one laptop (MacBook) |
| Distances | Official TSPLIB rules (EUC_2D rounded, GEO for burma14), so our gaps match the published optima exactly |

Two details matter when reading the numbers:

- NN and 2-opt are deterministic, so they were run once.
- Metaheuristics stop on **wall-clock time**, so the same seed can produce slightly different results across runs. That is why we report means and standard deviations rather than single runs.

## 5. Experiment 1: where exact algorithms hit the wall

*Setup:* the first *k* cities of berlin52, timing Brute Force (k = 6–11) and Held-Karp (k = 6–20). Both returned **identical optimal lengths** for every k ≤ 11, which cross-validates the implementations.

![Exact algorithm runtime](results/exp1_exact_runtime.png)

| n | 6 | 8 | 10 | 11 | 14 | 16 | 18 | 20 |
|---|---|---|---|---|---|---|---|---|
| Brute Force (s) | 0.0001 | 0.0029 | 0.235 | **2.52** | – | – | – | – |
| Held-Karp (s) | 0.00007 | 0.0003 | 0.0018 | 0.0042 | 0.055 | 0.285 | 1.44 | **7.03** |

**What the data say:**

- **Brute Force's per-step growth itself keeps rising** (×8.4 → ×9.7 → ×10.7), because (n−1)! gains a factor of about n with each added city. Extrapolating from 2.52 s at n = 11 gives about **17 hours at n = 15** and about **2,700 years at n = 20**.
- **Held-Karp grows about 2.2× per extra city**, which fits O(n²·2ⁿ). The DP turns a factorial problem into an exponential one, but it is still exponential. Scaling the measured 7.03 s by n²·2ⁿ gives about **6 minutes at n = 25**, **4.5 hours at n = 30** and **11 months at n = 40**. Memory also more than doubles per city.

**Deduction.** In practice, exact solving ends at about **20–25 stops**. Our proposal had guessed "around 30", and the measurements corrected that. A delivery route with 100+ stops is out of reach for exact methods no matter how much hardware you add, so the practical question becomes: *how close to optimal can we get within a fixed time?*

## 6. Experiment 2: quality under a fixed time budget

![Gap vs. problem size](results/exp2_gap_vs_n.png)

**Mean gap to optimum (%), 10 seeds** (`results/exp2_summary.csv`):

| Instance (n) | NN | 2-opt | **SA** | Tabu | ACO+2-opt | GA |
|---|---|---|---|---|---|---|
| burma14 (14) | 21.82 | 1.44 | 0.00 | 0.00 | 0.00 | 0.00 |
| berlin52 (52) | 19.07 | 6.87 | **0.00** | 1.31 | **0.00** | 6.05 |
| kroA100 (100) | 30.66 | 9.20 | **0.64** ± 0.33 | 1.33 ± 0.78 | 1.02 ± 0.53 | 6.28 |
| ch150 (150) | 25.47 | 1.81 | 1.78 | 1.77 | **1.06** | 6.61 |
| a280 (280) | 22.41 | 9.03 | **3.59** | 4.13 | 5.20 | 9.80 |
| **Mean of 5** | 23.89 | 5.67 | **1.20** | 1.71 | 1.45 | 5.75 |

### 6.1 What the results show

**(1) Local search plus an escape mechanism matters more than the specific algorithm.** All metaheuristics started from the same 23.9%-gap NN tour. SA, ACO and Tabu all ended near 1–2%, and the differences among them are mostly **within one standard deviation** (for example, kroA100: SA 0.64 ± 0.33 vs. ACO 1.02 ± 0.53). We therefore read them as one performance tier, not a strict ranking.

**(2) 2-opt stops at the first local optimum.** Plain 2-opt only accepts improving moves, so it stops when no single move helps: 9.2% on kroA100 and 9.0% on a280. On ch150 it happened to reach a good local optimum (1.81%). The metaheuristics use the same 2-opt neighbourhood but can move past such points.

![Convergence on kroA100](results/exp2_convergence.png)

**(3) Tabu and SA escape in different ways.** The convergence plot (kroA100, seed 0) shows the difference:

- **Tabu** escapes by *memory*. It deterministically takes the best candidate move and forbids recent edges, so it drops fastest (to ~3% within 0.1 s). Its short-term memory cannot climb out of deep basins, though, and it plateaus near 2.3%.
- **SA** escapes by *probability*. At high temperature it accepts worse tours, so its best tour does not improve for the first ~0.5 s. That broad early search pays off: as it cools it reaches about 0.3%.
- On berlin52, Tabu got stuck on some seeds (std **2.27**), while SA found the optimum on all 10.

**(4) Without local search, the GA has nothing to refine its tours.** OX crossover and inversion mutation recombine tours but never shorten them deliberately, so children are often worse than their parents. The GA plateaued at 7.2% after about 1.1 s, which points to lost population diversity, and on ch150 and a280 it did worse than a single 2-opt pass. The contrast with ACO is telling: ACO is also population-based, but once 2-opt was added it joined the top tier. (Section 9 tests this directly.)

**(5) The gaps widen with problem size.** The number of possible tours grows factorially, while our time budget grew only from 1 s to 10 s. SA and Tabu evaluate each move in O(1) and so try far more tours per second. ACO and GA rebuild whole tours, complete fewer iterations, and fall further behind on a280.

![NN vs 2-opt vs SA routes on kroA100](results/exp2_routes.png)

The route maps make the gaps visible:

- **NN** (30.7%) ends with long edges that cut across the map.
- **2-opt** (9.2%) removes the crossings but keeps some detours.
- **SA's best run** (0.2%) is almost indistinguishable from the optimum.

## 7. Experiment 3: how SA escapes local optima

![SA trace on kroA100](results/exp3_sa_trace.png)

The trace (kroA100, 5 s) shows three phases:

1. **0–0.5 s, explore.** The current tour gets *worse* than the NN start, peaking at about 155% gap, while the best tour stays unchanged. This is deliberate: high temperature lets SA leave the basin it started in.
2. **0.5–1.5 s, settle.** As T falls, worse moves are accepted less often and the current tour tightens quickly (at 1 s: current 8.9%, best 5.4%).
3. **After 2 s, refine.** SA behaves almost like 2-opt and converges.

This *shake first, polish later* pattern is the whole difference from 2-opt.

![Cooling schedule comparison](results/exp3_cooling.png)

| Cooling (fraction of the budget until T ≈ 0) | Mean gap | Std |
|---|---|---|
| Too fast (10%) | 2.21% | 1.26 |
| Fast (30%) | 1.71% | 0.91 |
| **Matched to budget (100%)** | **0.61%** | 0.50 |
| Too slow (300%, still warm at the end) | 0.69% | 0.49 |

**Deduction:**

- **Cooling too fast is costly.** The gap is 3.6× worse (2.21% vs. 0.61%) because SA freezes before it has explored, and then it behaves like 2-opt.
- **Cooling too slowly cost almost nothing in our range.** SA keeps the best tour it has seen, so staying warm does not lose earlier good tours.
- Our hypothesis that slow cooling fails to converge was therefore only **half confirmed**. The practical rule: **when unsure, cool too slowly rather than too fast.**

## 8. Experiment 4: from one tour to a fleet of trucks

*My individual extension, implemented in [`vrp_split.py`](vrp_split.py).*

Real delivery uses several capacity-limited trucks (a Vehicle Routing Problem). Does a better TSP tour still help once the stops are split across trucks? We used the classic **route-first, cluster-second** heuristic [13]:

1. Build one giant tour over all stops (NN, 2-opt or SA).
2. Starting from a depot, follow that order and send a truck back once it has made Q deliveries; the next truck continues the sequence.
3. Apply the identical split to every algorithm (trying both directions), so **any difference comes only from tour quality.**

*Assumptions:*

- The depot is the stop nearest the centroid.
- Each stop needs one unit of demand, and capacity Q ∈ {10, 20, 40} stops per truck.
- Trucks = ⌈customers / Q⌉, so every algorithm uses the same fleet size.
- SA results are the mean of 5 seeds with the Exp 2 time budget.

![Total distance by capacity](results/vrp_distance.png)

**Total distance saved by SA-based vs. NN-based plans** (`results/vrp_split.csv`):

| | Q = 10 | Q = 20 | Q = 40 |
|---|---|---|---|
| kroA100 (99 customers) | 10 trucks, **8.3%** | 5 trucks, **17.8%** | 3 trucks, **18.6%** |
| a280 (279 customers) | 28 trucks, **7.7%** | 14 trucks, **10.3%** | 7 trucks, **8.6%** |

![NN-based vs SA-based truck routes](results/vrp_routes.png)

**Deduction:**

- **The tour-quality advantage carries over to the fleet.** With the same number of trucks, SA-based plans drive 8–19% less. On the map, NN-based truck routes cross and overlap, while SA-based trucks each cover a compact area.
- **Operating conditions limit what the algorithm can gain.** With small trucks (Q = 10 on kroA100), repeated depot round trips dominate total distance and the saving drops to 8.3%, compared with about 18% at Q = 20–40.
- The value of a better routing algorithm depends on fleet parameters, not on the algorithm alone.

## 9. Extra experiment: does local search rescue the GA?

*Individual follow-up to a peer question, implemented in [`experiments/ga_local_search.py`](experiments/ga_local_search.py).*

**Hypothesis.** Section 6 argued that the GA is weak because it lacks local search, not because populations are a bad idea. If that is right, adding 2-opt (making it a *memetic algorithm* [14]) should close most of the gap.

**Design.** We made one change to the team GA: each generation, the best new child is improved with first-improvement 2-opt (stopped at the deadline). Everything else is unchanged: operators, parameters, NN start, time budget and seeds 0–9. Both variants were re-run in the same session, so each seed is a paired comparison.

![GA vs GA + 2-opt](results/extra_ga_2opt.png)

| Instance | GA mean gap (std) | GA + 2-opt mean gap (std) | Seeds where GA + 2-opt was better |
|---|---|---|---|
| burma14 | 0.00 (0.00) | 0.00 (0.00) | tie (both optimal) |
| berlin52 | 6.15 (1.61) | **5.93** (1.04) | 7 / 10 |
| kroA100 | 6.44 (2.07) | **4.66** (1.89) | 9 / 10 |
| ch150 | 6.81 (1.93) | **4.44** (3.33) | 7 / 10 |
| a280 | 11.16 (1.18) | **8.70** (1.40) | 9 / 10 |
| **Mean of 5** | 6.11 | **4.75** | **32 / 40** non-trivial runs |

*(This experiment ran on a different, slower machine than Exp 2, so the plain-GA numbers differ from Section 6 (e.g. a280 11.16% vs 9.80%). The comparison that matters is the paired one within this table.)*

**What this tells us:**

- **Local search helps the GA consistently.** It improved 32 of 40 non-trivial paired runs and cut the mean gap by about 22% relative (6.11% → 4.75%). This supports the diagnosis in Section 6.
- **But it does not close the gap to SA, Tabu or ACO (1.2–1.7%).** Two reasons follow from the design:
  - Each 2-opt call starts from an OX child of mostly random parents, so it needs many O(n²) passes before reaching a local optimum, which takes a large share of the time budget in Python.
  - ACO, by contrast, applies 2-opt to tours that are already short, because its construction is biased toward near neighbours (β = 3).
- **Conclusion: local search is necessary but not sufficient.** What matters is *where* it is applied and *how much search it gets per second*. A stronger memetic design would seed the population with NN or 2-opt tours, or apply cheaper local search (e.g. Or-opt) to every child.

## 10. Trade-offs: which algorithm to choose

### 10.1 Quality vs. time

| Need | Choose | Why |
|---|---|---|
| ≤ ~15 stops, proof of optimality required | **Held-Karp** | Optimal in well under a second up to ~16 stops |
| Instant answer, quality secondary | **NN → 2-opt** | Milliseconds; 2-opt cuts NN's ~24% gap to ~6% on average |
| 50–300 stops, seconds available | **SA** (or Tabu / ACO+2-opt) | ~1–4% gap in 3–10 s |
| Population-based method | **Only with local search** | GA without 2-opt is no better than 2-opt alone |

### 10.2 Average day vs. worst day

A dispatcher runs the planner **once per day** and uses that plan. Variance can therefore matter as much as the mean. On a280:

| a280 (280 stops) | Mean gap | Worst gap | Best gap | Std |
|---|---|---|---|---|
| SA | **3.59%** | 5.86% | 1.71% | 1.59 |
| Tabu | 4.13% | **4.81%** | 3.64% | **0.41** |
| ACO + 2-opt | 5.20% | 6.51% | 4.34% | 0.77 |
| GA | 9.80% | 10.20% | 8.57% | 0.48 |

- **SA minimizes long-run average cost**, but individual runs vary.
- **Tabu is the predictable choice.** Its worst run (4.81%) beats SA's worst (5.86%), which matters when driver shift lengths must be guaranteed.
- SA's randomness is both what lets it escape local optima and what makes its runs vary. In practice you can **run it several times and keep the best** (SA's best of 10: 1.71%).

### 10.3 What a gap costs

The gap is extra distance, which means extra fuel and driver time. On a280, 10 s of SA shortens the NN route by **15.4%** (3157 → 2672). On kroA100 the saving is **23.0%** (27807 → 21418).

As an illustration (assumed figures): a 100 km/day NN route at ₩1,000/km would save about **15 km per day, or about 5,500 km and ₩5.5M per vehicle per year.** Fleets multiply that by hundreds, which is consistent with the scale of ORION's reported savings [2].

## 11. Hypotheses vs. results

| Proposal hypothesis | Observed | Verdict |
|---|---|---|
| Brute Force limit ≈ n = 10–12 | 2.5 s at n = 11, growth ≈ ×10 per city | ✅ Confirmed |
| Held-Karp limit ≈ n = 30 | 7 s at n = 20, ×2.2 per city → practical limit 20–25 | ⚠️ Revised |
| NN is 12–29% above optimal | 19.1–30.7% | ✅ Mostly (range adjusted) |
| Tabu, ACO, SA all within ~1% | 0–1.8% for n = 52–150; 3.6–5.2% at n = 280 | ✅ For medium sizes |
| Ranking Tabu > ACO > SA | SA > ACO > Tabu, differences within std | ⚠️ Same tier, different order |
| GA ≈ 7–9% | 6.0–6.6% (n = 52–150), 9.8% (n = 280) | ✅ Mostly |
| SA overcomes both exact slowness and NN quality | 280 stops, 10 s, 3.6% | ✅ Confirmed |
| The effect is specific to SA | Tabu and ACO match it; only GA without local search lags | ✅ Shared by metaheuristics with local search |
| Too-fast cooling gets stuck, too-slow fails to converge | Fast side confirmed (2.21% vs 0.61%); slow side not (0.69%) | ⚠️ Half confirmed |

**Changes from the proposal:**

- We used **TSPLIB instances with known optima** (n = 14–280) instead of synthetic data, so every gap is exact.
- We dropped the planned Sejong City road-map demo to focus on the core comparison. Real-world-based instances (Berlin, Myanmar, circuit-board drilling) partly fill that role.
- ACO became **ACO + 2-opt**, as explained in Section 3.

## 12. Limitations and future work

- **Benchmarks, not road networks.** We used Euclidean and geographic distances so that exact gaps could be computed. Applying the methods to real road distances, such as the Sejong City road network, remains future work.
- **TSP is a simplification of real delivery.** Real problems add capacities, time windows, traffic and multiple depots. Experiment 4 adds capacity only, using a deliberately simple split that is identical for all algorithms.
- **Implementation and runtime effects.** Everything is pure Python and compared under wall-clock limits, so absolute numbers depend on language and hardware. Time-based stopping also makes seeds not perfectly reproducible, which is why we report statistics over 10 seeds. Even so, results such as SA seed 0 differ slightly between Exp 2 and Exp 3.
- **Parameter tuning.** All metaheuristics use reasonable defaults rather than per-instance tuning. Experiment 3 shows how much one parameter (cooling) can matter.

## 13. Reproducing the results

```bash
pip install matplotlib            # the only dependency (Python 3)

python check.py                   # unit checks: validity + known optima; ends with "모두 통과!" (all passed)
python run_all.py --quick         # 1–2 min smoke test (numbers not for reporting)
python run_all.py                 # Experiments 1–3, about 25 min → results/exp*.csv, *.png
python vrp_split.py               # Experiment 4, about 1–2 min → results/vrp_*.csv/png/json
python experiments/ga_local_search.py   # Extra experiment, about 9 min → results/extra_ga_2opt*
python export_demo.py             # results → demo/data.json for the web demo
python animate_sa.py              # SA animation GIF for the presentation
```

For timing fairness, run the full experiments in one session on one machine with nothing else heavy running.

## 14. Repository structure

```
.
├── README.md                  ← this write-up
├── common.py                  TSPLIB parser, distance matrix, tour length, gap, timer, OPTIMA
├── algorithms/
│   ├── exact.py               Brute Force, Held-Karp
│   ├── heuristics.py          Nearest Neighbor, 2-opt (O(1) move delta)
│   ├── sa.py                  Simulated Annealing (time-based cooling)
│   ├── metaheuristics.py      Tabu Search, Genetic Algorithm
│   └── aco.py                 Ant Colony Optimization + 2-opt
├── check.py                   automated correctness checks
├── run_all.py                 Experiments 1–3 pipeline
├── vrp_split.py               Experiment 4: route-first, cluster-second multi-truck split
├── experiments/
│   └── ga_local_search.py     Extra: GA vs GA + 2-opt (memetic)
├── export_demo.py             builds demo/data.json
├── animate_sa.py              SA animation
├── data/                      5 TSPLIB instances (+ README)
├── results/                   all CSVs and figures referenced above
├── demo/data.json             preprocessed data for the web demo
└── docs/
    ├── RESULTS_ko.md          full results & interpretation (Korean, team master document)
    ├── presentation_script_ko_en.md   final presentation script (Korean review + English delivery)
    ├── SCRIPT_GUIDE_ko.md     slide plan & script guidelines I wrote for the team
    ├── DEMO_GUIDE_ko.md       demo site specification I wrote for the team
    ├── proposal_A2.pdf        project proposal
    └── team/                  original team README, task list, progress notes
```

Code comments are in Korean, because the codebase was written as a team onboarding resource. Function names, signatures and this write-up are in English.

## 15. References

1. Cascadia (2024). *Share of last-mile delivery costs out of total shipping costs in 2018 and 2023.* Statista. https://www.statista.com/statistics/1434298/last-mile-share-of-total-shipping-costs/
2. INFORMS. *UPS On-Road Integrated Optimization and Navigation (ORION) Project*, O.R. & Analytics Success Stories (Franz Edelman Award 2016). https://www.informs.org/Impact/O.R.-Analytics-Success-Stories/Optimizing-Delivery-Routes · See also Holland, C. et al. (2017). UPS Optimizes Delivery Routes. *Interfaces*, 47(1), 8–23.
3. Clevenger, S. (2016). UPS routing program ORION helps drivers trim miles, reduce costs. *Transport Topics.* https://ttnews.com/articles/ups-routing-program-orion-helps-drivers-trim-miles-reduce-costs
4. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness.* W. H. Freeman.
5. Held, M., & Karp, R. M. (1962). A dynamic programming approach to sequencing problems. *Journal of the SIAM*, 10(1), 196–210.
6. Croes, G. A. (1958). A method for solving traveling-salesman problems. *Operations Research*, 6(6), 791–812.
7. Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science*, 220(4598), 671–680.
8. Glover, F. (1989). Tabu search, Part I. *ORSA Journal on Computing*, 1(3), 190–206.
9. Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning.* Addison-Wesley. (Order crossover: Davis, L., 1985, IJCAI.)
10. Dorigo, M., & Gambardella, L. M. (1997). Ant colony system: A cooperative learning approach to the traveling salesman problem. *IEEE Transactions on Evolutionary Computation*, 1(1), 53–66.
11. Dorigo, M., & Stützle, T. (2004). *Ant Colony Optimization.* MIT Press.
12. Reinelt, G. (1991). TSPLIB: A traveling salesman problem library. *ORSA Journal on Computing*, 3(4), 376–384. Data: http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/
13. Beasley, J. E. (1983). Route first—cluster second methods for vehicle routing. *Omega*, 11(4), 403–408.
14. Moscato, P. (1989). *On evolution, search, optimization, genetic algorithms and martial arts: Towards memetic algorithms.* Caltech Concurrent Computation Program, Report 826.

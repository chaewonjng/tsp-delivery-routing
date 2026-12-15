# Data

Five TSP instances from TSPLIB (the standard TSP benchmark library), unmodified. Code loads them by name, e.g. `load_instance("berlin52")`. The `.tsp` files use the standard format and need no cleaning, so do not edit them.

| File | Cities | Official optimum | What it is | Used in |
|---|---|---|---|---|
| `burma14.tsp` | 14 | 3323 | Real cities in Myanmar (latitude/longitude) | Exp 2, Held-Karp sanity check |
| `berlin52.tsp` | 52 | 7542 | Real locations in Berlin | Exp 1 (first k cities), Exp 2, check.py |
| `kroA100.tsp` | 100 | 21282 | Standard random-placement instance | Exp 2, Exp 3, Exp 4, SA animation |
| `ch150.tsp` | 150 | 6528 | Standard instance | Exp 2 |
| `a280.tsp` | 280 | 2579 | Drill-hole positions on a real circuit board | Exp 2, Exp 4 (largest instance) |

The official optima are stored in `OPTIMA` in `common.py` and serve as ground truth for the gap ("how many % longer than optimal").

Source: Reinelt, G. (1991). TSPLIB: A traveling salesman problem library. *ORSA Journal on Computing*, 3(4), 376–384. http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/

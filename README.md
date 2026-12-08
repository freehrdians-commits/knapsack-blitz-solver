# Knapsack Blitz Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/freehrdians-commits/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/freehrdians-commits/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver for the [make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) ($2, top 3 paid).

## How it works

`main.py` (Python 3.13, standard library only) reads a batch of cases from
`/input/<id>.in` and writes one optimal value per case to `/output/<id>.out`.
Each case is solved exactly, picking the cheapest method for its shape:

- every usable item fits → their total value;
- `n * W <= 2,000,000` → DP over capacities (C-speed slice/map updates,
  plain descending loop for small capacities);
- `n * total value <= 2,000,000` → DP over values (minimum weight per value);
- `n <= 30` → meet in the middle;
- otherwise → Pareto-frontier DP (exact safety net).

Deterministic: two runs write byte-identical output. No network, no
dependencies, no sleeping — pure CPU work.

## Local check

```sh
mkdir -p /tmp/knap-in /tmp/knap-out
cp <kit>/examples/input/*.in /tmp/knap-in/
MAKEFUN_INPUT_DIR=/tmp/knap-in MAKEFUN_OUTPUT_DIR=/tmp/knap-out python3 main.py
diff /tmp/knap-out/*.out <kit>/examples/reference/
```

All 4 public examples match their reference outputs, and 600 random small
cases match a brute-force exhaustive solver.

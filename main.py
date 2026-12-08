"""Exact 0/1 knapsack solver for the make.fun "0/1 Knapsack Blitz" bounty.

Reads a batch of cases from /input/<id>.in and writes one answer per case
to /output/<id>.out (input/output dirs overridable with MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR; falls back to stdin/stdout when /input is absent, for
local testing only). Python 3.13, standard library only, no network.

Exact methods, picked per case by the cheapest bound (RULES.txt guarantees
every case meets at least one):
  * all usable items fit            -> their total value
  * n * W <= 2,000,000              -> DP over capacities (slice/map, C speed)
  * n * total value <= 2,000,000    -> DP over values (min weight per value)
  * n <= 30                         -> meet in the middle
  * otherwise                       -> Pareto-frontier DP (exact safety net)
"""

import bisect
import os
import sys
from itertools import repeat
from operator import add

CAP = 2_000_000
# Below this capacity the per-item slice/map overhead beats the plain loop's
# per-element Python cost, so use a descending loop instead.
LOOP_CAP = 512


def solve_capacity(items, W):
    """DP over capacities; dp[c] = best value with total weight <= c."""
    dp = [0] * (W + 1)
    if W <= LOOP_CAP:
        for w, v in items:
            if w > W or v == 0:
                continue
            d = dp
            for c in range(W, w - 1, -1):
                nv = d[c - w] + v
                if nv > d[c]:
                    d[c] = nv
        return dp[W]
    max_fn = max
    for w, v in items:
        if w > W or v == 0:
            continue
        span = W + 1 - w
        cand = map(add, dp[:span], repeat(v))
        dp[w:] = list(map(max_fn, dp[w:], cand))
    return dp[W]


def solve_value(items, W):
    """DP over values; dp[v] = min weight achieving value v."""
    total_v = 0
    for _, v in items:
        total_v += v
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    min_fn = min
    for w, v in items:
        if v == 0:
            continue
        span = total_v + 1 - v
        cand = map(add, dp[:span], repeat(w))
        dp[v:] = list(map(min_fn, dp[v:], cand))
    ok = [d <= W for d in dp]
    return total_v - ok[::-1].index(True)


def _subsets(part, W):
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    return subs


def solve_mitm(items, W):
    """Meet in the middle for n <= 30."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        j = bisect.bisect_right(rw, W - w) - 1
        if j >= 0:
            s = v + rv[j]
            if s > ans:
                ans = s
    return ans


def solve_frontier(items, W):
    """Pareto-frontier DP: exact fallback, keeps nondominated (w, v) pairs."""
    front = [(0, 0)]
    for w, v in items:
        if w > W or v == 0:
            continue
        cand = [(sw + w, sv + v) for sw, sv in front if sw + w <= W]
        merged = sorted(front + cand)
        pruned = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                best = sv
                pruned.append((sw, sv))
        front = pruned
    return front[-1][1] if front else 0


def solve_case(items, W):
    """items: usable (w <= W, v > 0) pairs. Returns the exact optimum."""
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(items)
    cap_cells = n * W
    val_cells = n * total_v
    if cap_cells <= CAP and W <= CAP and cap_cells <= val_cells:
        return solve_capacity(items, W)
    if val_cells <= CAP:
        return solve_value(items, W)
    if cap_cells <= CAP and W <= CAP:
        return solve_capacity(items, W)
    if n <= 30:
        return solve_mitm(items, W)
    return solve_frontier(items, W)


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
        for fn in names:
            with open(os.path.join(in_dir, fn), "rb") as f:
                data = f.read()
            answers = solve_batch(data)
            out_name = fn[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w") as f:
                f.write("\n".join(answers))
                if answers:
                    f.write("\n")
    else:
        data = sys.stdin.buffer.read()
        answers = solve_batch(data)
        sys.stdout.write("\n".join(answers))
        if answers:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()

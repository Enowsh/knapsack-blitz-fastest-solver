# 0/1 Knapsack Blitz — exact solver, Python 3.13, standard library only.
#
# Run as: python3 -P -s main.py
# Reads the batch from <input>/<id>.in (the only file in that directory,
# or MAKEFUN_INPUT_DIR when the harness sets it) and writes one answer
# per case to <output>/<id>.out (or MAKEFUN_OUTPUT_DIR). Standard input
# is closed on the grader and standard output is not read, so the entry
# never uses either except as a local fallback when no input directory
# exists at all.
#
# Input: first line T; per case a line "N W", then N lines "weight value".
# Output: one line per case, the exact maximum total value.
#
# Every case is guaranteed to meet at least one of four bounds (with n
# the number of usable items, weight <= W, value > 0):
#   (1) n * W <= 2,000,000            -> DP over capacities
#   (2) n * total value <= 2,000,000  -> DP over values (min weight)
#   (3) n <= 30                       -> meet in the middle
#   (4) total weight <= W             -> every usable item fits
# This program picks, per case, the cheapest of the methods the case's
# numbers allow, so a DP over capacities alone is never run on a case
# with a huge W, and a DP over values alone is never run on a case with
# huge values. All four methods are exact; no heuristic is used anywhere.
#
# Speed notes (the final grades CPU time, and the grader runs Python
# about 4-5x slower than a fast laptop under a 1-1.6 s cap per test):
# - Parsing is one C-level split + map(int, ...).
# - Both DPs update a whole array per item with a single list
#   comprehension, which benchmarks showed beats map(max, ...), an
#   explicit descending loop and a two-pass form on the practice data.
# - Meet in the middle enumerates each half once, prunes each half to
#   its Pareto frontier (same weight, lower value, or heavier with no
#   more value can never help a combined solution), then binary-searches.

import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def weight_dp(items, cap):
    """Max value with total weight <= cap. dp[c] = best value, weight <= c."""
    dp = [0] * (cap + 1)
    for w, v in items:
        # new[c] = max(dp[c], dp[c - w] + v) for c >= w; dp[c] unchanged below w.
        # The comprehension is fully built before the slice assignment, so
        # dp on the right is the previous item's table. A list comprehension
        # beat map(max, ...), an explicit descending loop and a two-pass
        # form in benchmarks on the practice data (about 60 ns per cell
        # on this machine).
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:cap + 1 - w])]
    return dp[cap]


def value_dp(items, cap, total_value):
    """Min weight to reach each exact value; answer is the largest value
    whose min weight fits in cap."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:total_value + 1 - v])]
    ans = total_value
    while ans and dp[ans] > cap:
        ans -= 1
    return ans


def _frontier(part, cap):
    """All subset (weight, value) pairs of part with weight <= cap,
    pruned to the Pareto frontier: sorted by weight, values strictly
    increasing. A pair that another pair beats on both weight and value
    can never belong to an optimal combined solution."""
    subs = [(0, 0)]
    for w, v in part:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= cap]
    subs.sort()
    out = []
    best = -1
    for w, v in subs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def meet_in_middle(items, cap):
    """Exact for n <= 30: split in half, enumerate both halves, prune,
    then for each left pair take the best fitting right pair."""
    half = len(items) // 2
    left = _frontier(items[:half], cap)
    right = _frontier(items[half:], cap)
    r_weights = [w for w, _ in right]
    r_values = [v for _, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(r_weights, cap - w) - 1
        if i >= 0:
            tot = v + r_values[i]
            if tot > best:
                best = tot
    return best


def pareto_frontier(items, cap):
    """Exact fallback: keep the list of non-dominated (weight, value)
    pairs, merging each item in. Used only if no bound's method applies
    (the rules guarantee one does); its size is bounded by the number of
    distinct weights/values that fit, so it stays small on real cases."""
    pairs = [(0, 0)]
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in pairs if pw + w <= cap]
        merged = sorted(pairs + new)
        out = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                out.append((pw, pv))
                best = pv
        pairs = out
    return pairs[-1][1] if pairs else 0


def solve_case(items, cap, total_weight, total_value):
    n = len(items)
    if n == 0 or cap == 0:
        return 0
    if total_weight <= cap:
        return total_value
    # Estimated work of each exact method; only methods the case's
    # numbers allow are considered. DP cells cost ~1 unit each; a
    # meet-in-the-middle subset costs a few units (tuple work + sort).
    best_cost = None
    best_method = None
    if cap <= 2000000:
        cost = n * cap
        if cost <= 2000000:
            best_cost, best_method = cost, 0
    if total_value <= 2000000:
        cost = n * total_value
        if cost <= 2000000 and (best_cost is None or cost < best_cost):
            best_cost, best_method = cost, 1
    if n <= 30:
        cost = ((1 << (n // 2)) + (1 << (n - n // 2))) * 4
        if best_cost is None or cost < best_cost:
            best_cost, best_method = cost, 2
    if best_method == 0:
        return weight_dp(items, cap)
    if best_method == 1:
        return value_dp(items, cap, total_value)
    if best_method == 2:
        return meet_in_middle(items, cap)
    return pareto_frontier(items, cap)


def solve_all(nums):
    """nums is the whole input as ints. Returns the answer lines."""
    pos = 0
    total = len(nums)
    if total == 0:
        return []
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= total:
            break
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        items = []
        total_weight = 0
        total_value = 0
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= cap and v > 0:
                items.append((w, v))
                total_weight += w
                total_value += v
        out.append(str(solve_case(items, cap, total_weight, total_value)))
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = sorted(fn for fn in os.listdir(in_dir) if fn.endswith(".in"))
    except OSError:
        names = []
    if not names:
        # No input directory (local use only; the grader always mounts
        # one): read the batch from stdin, write answers to stdout.
        data = sys.stdin.buffer.read()
        sys.stdout.write("\n".join(solve_all(list(map(int, data.split())))))
        if data:
            sys.stdout.write("\n")
        return
    in_path = os.path.join(in_dir, names[0])
    case_id = names[0][:-3]
    with open(in_path, "rb") as f:
        data = f.read()
    answers = solve_all(list(map(int, data.split())))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")


if __name__ == "__main__":
    main()

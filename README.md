[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Enowsh/knapsack-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Enowsh/knapsack-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz — entry for make.fun

Competition: `u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313`
("0/1 Knapsack Blitz: Fastest Solver Wins", free entry, $2 prize pool).
Account: @jolly-koala-58-9291. Deadline: 2026-12-11 22:00 UTC.

## Entry

`main.py` — one Python 3.13 program, standard library only, no network.

Run as `python3 -P -s main.py`. It reads the batch from
`<input>/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes one answer per
case to `<output>/<id>.out` (or `MAKEFUN_OUTPUT_DIR`). It never uses
standard input/output on the grader (a stdin/stdout fallback exists
only for local use when no input directory is present).

## Method (exact, no heuristics)

Per case, with n = usable items (weight <= W, value > 0):

- total weight <= W: answer is the total value (every usable item fits).
- Else pick the cheapest exact method the case's numbers allow:
  - `n * W <= 2,000,000`: DP over capacities (list-comprehension update,
    ~60 ns/cell locally).
  - `n * total value <= 2,000,000`: DP over values (min weight per value).
  - `n <= 30`: meet in the middle (both halves pruned to their Pareto
    frontier, then binary search).
  - Otherwise (cannot happen under the stated bounds): Pareto-frontier
    merge as a fallback.

## Local results (Python 3.12, this machine; grader runs ~4-5x slower)

- All 4 public examples pass exactly: ex1/ex2/ex3 in ~0.03 s each,
  p1-practice in ~0.11 s (cap 1.6 s).
- Synthetic suites mirroring the 10 hidden tests (edge cases, 1500
  small random cases vs brute force, 3x 15000-item all-fit, N=20000
  W=4000, N=20000 W=60, MITM n=26/28/30, N=150 W=8000, 20 cases
  N=80..120, 2x N=500 values 1..4, 40 mixed cases): all pass, slowest
  suite 0.16 s locally against a 1.5-1.6 s cap.
- Two runs of p1-practice are byte-identical.

## Before submission (not done here)

- `grade-local` needs Docker (not installed on this machine) or a
  host python3.13 (only 3.12 here) — see report for the exact failures.
- Create the submission repo: either run the kit's `init` in this
  directory while it is empty (source-bundle path; it adds the LICENSE),
  or add a MIT LICENSE + `.makefun/owner.json` (`{"wallet":
  "2mPqXJMFkCd63kjkbWKzdUeTS67pxUMwggwfKq23arP9"}`) and commit + push
  to GitHub (GitHub login still to be confirmed).
- Bundle transcripts with the kit CLI (this build was done by a Muse
  subagent; the top-level agent must attach the Muse usage rows and
  bundle/submit — a subagent cannot do that itself).

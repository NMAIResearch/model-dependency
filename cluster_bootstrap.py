#!/usr/bin/env python3
"""cluster_bootstrap.py - the clustered analysis behind sections 4.1 and 4.3.

WHY THIS EXISTS. Section 6 says every table is regenerable from stored per-call outputs,
and until now the clustered intervals were the exception: they were computed once, by hand,
and never committed. That is the reproducibility gap this paper is about, sitting inside the
paper. This script closes it.

THE UNIT OF ANALYSIS IS THE FILING, NOT THE QUESTION. Twenty questions come from each
filing and answers within a filing are correlated, so treating 472 questions as 472
independent trials overstates the evidence. That error is what inflated the condition-E
finding from a capability law to a single-family effect (see condition_e_worked_example.md).
Here we resample FILINGS with replacement and recompute the statistic on each resample.

STATISTIC. For a pair of conditions (X, Y), the aggregate misattribution DROP = count(X) -
count(Y), summed over the resampled filings. A positive drop means Y has fewer
misattributions than X, i.e. Y is the better rendering. A 95 percent percentile interval
excluding zero means the effect does not depend on which filings are in the sample.

SAMPLE. Restricted to the 25 filings condition A uses, because that is the only set every
condition shares. The gemma3 models additionally carry a 90-company condition-B run from
before the ticker filter existed; it is excluded here so the comparison is like for like.
See section 8 on what that 25-filing restriction costs.

Usage:
    python3 cluster_bootstrap.py              # all pairs, all models
    python3 cluster_bootstrap.py --n 20000    # more resamples
"""
import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
RESULTS = HERE / "hard_results.jsonl"

# (label, condition X, condition Y, what the comparison tests)
PAIRS = [
    ("A vs B", "a", "b", "grid destroyed vs intact"),
    ("B vs C", "c", "b", "grid vs CSV (drop = C - B)"),
    ("C vs D", "c", "d", "CSV vs unaligned pipe"),
    ("C vs E", "c", "e", "CSV vs separators stripped"),
]


def load():
    rows = []
    for line in RESULTS.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        # rows written before the A/B split carry no condition; they are all A
        if not r.get("condition"):
            r["condition"] = "a"
        rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10000, help="bootstrap resamples")
    ap.add_argument("--seed", type=int, default=20260724)
    a = ap.parse_args()

    rows = load()
    fair = {r["ticker"] for r in rows if r["condition"] == "a"}
    models = sorted({r["model"] for r in rows if r["model"] != "qwen3.6:27b-q8_0"})

    # (model, condition, ticker) -> misattribution count, and the set of conditions present
    mis = defaultdict(int)
    have = defaultdict(set)
    for r in rows:
        if r["ticker"] not in fair:
            continue
        key = (r["model"], r["condition"])
        have[key].add(r["ticker"])
        if r["verdict"] == "MISATTRIBUTED":
            mis[(r["model"], r["condition"], r["ticker"])] += 1

    tickers = sorted(fair)
    print(f"cluster bootstrap: {a.n} resamples of {len(tickers)} filings, seed {a.seed}")
    print("drop > 0 means the SECOND condition named has fewer misattributions\n")

    for label, cx, cy, note in PAIRS:
        print(f"=== {label}  ({note}) ===")
        print(f"  {'model':18s} {'drop':>6s} {'95% CI':>16s}   survives")
        survived = 0
        eligible = 0
        for m in models:
            if not have.get((m, cx)) or not have.get((m, cy)):
                print(f"  {m:18s} {'--':>6s} {'no data':>16s}")
                continue
            eligible += 1
            per = {t: mis[(m, cx, t)] - mis[(m, cy, t)] for t in tickers}
            obs = sum(per.values())
            rng = random.Random(a.seed)
            draws = []
            n_t = len(tickers)
            for _ in range(a.n):
                draws.append(sum(per[tickers[rng.randrange(n_t)]] for _ in range(n_t)))
            draws.sort()
            lo = draws[int(0.025 * a.n)]
            hi = draws[int(0.975 * a.n) - 1]
            ok = lo > 0 or hi < 0
            survived += ok
            print(f"  {m:18s} {obs:6d} {f'[{lo}, {hi}]':>16s}   {'yes' if ok else 'no'}")
        print(f"  --> survives clustering on {survived} of {eligible} models\n")


if __name__ == "__main__":
    main()
